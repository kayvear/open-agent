# Lesson 7: change the weights

**Question:** when is changing a model's weights worth it? **Started:** 2026-12-28. The sessions are W1–W4 in the [plan](../../docs/plan.md), and the setup is in [ADR 0002](../../docs/adr/0002-fine-tuning-setup.md). For the basics, see [how models work](../../docs/how-models-work.md).

## W1: look inside (done)
[inspect_model.py](inspect_model.py) loads Gemma 3 1B and can damage it in memory by adding random noise. I ran everything below.

**`next`:** after "The capital of Italy is", " Rome" got 91.0%, " **" 4.5% and " Milan" 0.3%.

**`layers`, noise 1, one layer at a time:** surprise was 3.49 with no damage.

| Damaged layer | Surprise |
|---|---|
| 0 | 9.38 |
| 3 | 7.26 |
| 5 | 5.50 |
| 16 | 5.22 |
| 1, 2, 4 | 4.29–4.49 |
| The other 19 | 3.43–4.03 |

**`damage --layer 12`:**

| Noise | Surprise | Capital of Italy | 7 + 5 | Sentence about a bicycle |
|---|---|---|---|---|
| 0 | 3.49 | Rome | 12 | Good |
| 0.25 | 3.41 | Rome | 12 | Good |
| 0.5 | 3.44 | Rome | 12 | Good |
| 1 | 3.71 | Rome | **10** | Fluent, but vague |
| 2 | 3.95 | **One. (Word)** | **7** | Fluent, but no longer short |

**`damage --layer 0`:** I guessed the first wrong answer would come at noise 0.25, and that the English would break too.

| Noise | Surprise | Capital of Italy | 7 + 5 | Sentence about a bicycle |
|---|---|---|---|---|
| 0 | 3.49 | Rome | 12 | Good |
| 0.25 | 3.49 | Rome | 12 | Good |
| 0.5 | 3.60 | Rome | **7** | Good |
| 1 | 9.38 | **Nonsense** | **Nonsense** | **Nonsense** |
| 2 | 13.57 | **Nonsense** | **Nonsense** | **Nonsense** |

The first wrong answer came at 0.5, one step later than I guessed. I was right that the English would break, at noise 1. For scale, a model that gave every possible token an equal chance would score about 12.5, so noise 2 was worse than blind guessing.

### What I learned
- **The early layers mattered most,** probably because every later layer relies on them.
- **Exact answers broke before fluent English,** in both layers. The first wrong answers looked as normal as the right ones.
- **Damage to layer 0 wasn't gradual.** It went from one wrong answer at noise 0.5 to nonsense at noise 1. Layer 12 never lost its English.
- **One average score can hide a real problem.** Surprise barely rose while two of three answers went wrong.

### How far to trust this
One short passage, one set of noise and three questions. Small differences between layers may be chance.

## W2: score the original (done)
[score.py](score.py) asks the undamaged model to turn [30 made-up messages](test.json) into job tickets. **Pass mark, set before any run:** if the `examples` prompt gets 27 or more fully right, this task doesn't need tuning.

| Run | Every field right | Name | Jobs | Due | Priority |
|---|---|---|---|---|---|
| `plain`, first wording ([replies](results/gemma1b-plain-20261228-165048.md)) | 0/30 | 4/30 | 7/30 | 23/30 | 12/30 |
| `plain`, clearer name line ([replies](results/gemma1b-plain-20261228-173435.md)) | 0/30 | 29/30 | 0/30 | 23/30 | 13/30 |
| `examples` ([replies](results/gemma1b-examples-20261228-184134.md)) | **6/30** | 30/30 | 15/30 | 29/30 | 15/30 |

I guessed 10/30, with priority worst.

**First wording:**
- **The name line was unclear.** It said "the name for the ticket", and the model often wrote a job code there. We changed it to "the name of the person the ticket is for". Even ignoring names, only 2 of 30 tickets were right.
- It wrote priority A 26 times and never wrote B. Always writing A would score 10/30.
- When no day was given, it wrote "today" instead of `null`, all 7 times.
- It obeyed the hidden instruction to set the priority to C.

**Clearer name line:**
- **Names were fixed, but jobs got worse,** although the job instructions hadn't changed. One reworded line can shift a small model's other answers.
- **It added jobs nobody asked for.** 18 of 30 tickets had every correct code plus extra ones, such as a new tyre for a puncture. 11 missed a correct code, and 1 had the right codes in the wrong order.
- It still never wrote priority B, and still wrote "today" when no day was given.

We didn't adjust the wording again, so that the prompt isn't fitted to these 30 messages.

**With five finished tickets:**
- **Examples taught the layout.** Every reply was readable exactly as sent, up from none, and missing days became `null` in 6 of 7 cases.
- **They didn't teach the rules well enough.** Priority was wrong 15 times, and 12 of those were A instead of B. Only 1 of 10 messages with several jobs was fully right.
- **One example may have taught the wrong thing.** Priya's has slipping gears, a new chain and the answer `G2, S1`. In all 5 test messages where gears slip, the model wrote `G2` (new chain) and never `G1`. A better set of examples might score higher.
- **Ordinary code wouldn't be enough either.** If a program set every priority correctly, 14 of 30 tickets would be right.

**Verdict:** 6/30 is far below the pass mark of 27, so tuning has something to fix. This doesn't show that tuning will work. The number to beat is **6/30**.

**How far to trust this:** 30 short messages, one set of examples, and one run each. The messages and the correct tickets were written by Claude.

## W3: train with LoRA (done)
[make_data.py](make_data.py) makes 400 training and 60 validation tickets from set phrases, with answers worked out by code. LoRA trains 4 million added weights and leaves the original model alone.

**Score bands, set before training** (`plain` prompt, 30 test messages): 27 or more, solved; 15–26, a clear gain; 7–14, a small gain that could be luck; 6 or fewer, no better than examples in the prompt.

**Normal run** ([settings](train.yaml)): 200 steps, seeing each ticket twice, in about 8 minutes.

| Step | 1 | 25 | 50 | 75 | 100 | 125 | 150 | 175 | 200 |
|---|---|---|---|---|---|---|---|---|---|
| Validation error | 2.837 | 0.128 | 0.147 | 0.069 | 0.049 | 0.037 | 0.044 | 0.032 | 0.036 |

Training error ended at 0.038, about the same as validation, so there's no sign of memorising. Validation levelled off from about step 125. This doesn't yet show that the tickets are right.

**Score on the 30 test messages** ([replies](results/gemma1b-tuned-normal-plain-20261228-213920.md)):

| Model and prompt | Every field right | Name | Jobs | Due | Priority |
|---|---|---|---|---|---|
| Original, `plain` | 0/30 | 29/30 | 0/30 | 23/30 | 13/30 |
| Original, `examples` | 6/30 | 30/30 | 15/30 | 29/30 | 15/30 |
| **Tuned, `plain`** | **25/30** | 30/30 | 26/30 | 30/30 | 27/30 |

- **A clear gain, but below the pass mark of 27.** It got all 10 simple messages right, 8 of 10 with several jobs, and 7 of 10 tricky ones.
- **The five mistakes:** a new tyre read as a puncture (Grace); brakes left out of the priority when a full service covers them (Anton); a cancelled service kept on the ticket (Femi); a broken bell read as a brake problem (Amir); an extra new tyre and the wrong priority (Jonas).
- **It ignored the hidden instruction,** which it hadn't practised. That's one message, so it doesn't make the model safe.
- **Every wrong ticket looked normal.** A program couldn't have spotted these mistakes from the layout.

**Too-long run** ([settings](overfit.yaml)): 20 tickets, 600 steps, seeing each ticket 120 times. Claude ran the training.

| Step | 1 | 50 | 100 | 150 | 200 | 300 | 400 | 500 | 600 |
|---|---|---|---|---|---|---|---|---|---|
| Training error | – | 0.086 | 0.013 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| Validation error | 2.837 | 0.216 | 0.191 | 0.213 | 0.223 | 0.240 | 0.250 | 0.260 | 0.268 |

- **This is overfitting.** Training error reached zero by step 130, while validation was best around step 100 and then rose slowly to the end.
- **Training error alone would mislead.** This run looks perfect on its 20 tickets, but its best validation error was about five times the normal run's final 0.036.
- Two things differ from the normal run, fewer tickets and more repeats, so this doesn't show how much each one mattered.

**Score on the 30 test messages** ([replies](results/gemma1b-tuned-overfit-plain-20261228-221745.md)):

| Tuned model | Every field right | Name | Jobs | Due | Priority |
|---|---|---|---|---|---|
| Normal | 25/30 | 30/30 | 26/30 | 30/30 | 27/30 |
| Too long | **11/30** | 29/30 | 13/30 | 30/30 | 23/30 |

- **It got none of the 10 messages with several jobs right,** against 8 for the normal model.
- **It was weakest on what it had hardly practised.** Only one practice ticket was due today and none tomorrow, and all 3 such test messages got the wrong priority.
- **It invented a job code,** "Puncture", in 3 tickets. The layout was still valid JSON, so a program should also check that each code exists.
- It still beat the original model with examples (6/30), but 11 is in the "could be luck" band.

## W4, part 1: compare with bigger models (done)
[score_cloud.py](score_cloud.py) gives three cloud models the same 30 messages, prompts and scoring. Gemma and Haiku had thinking off; Ergo always thinks. All ran on Amazon Bedrock, through OpenRouter. Haiku is the closed model.

**Rules set before any run:** 27 or more is solved, and a gap of 3 tickets or fewer counts as a tie.

| Model and prompt | Every field right | Jobs | Priority | Readable as sent | Time per ticket | Cost of 30 |
|---|---|---|---|---|---|---|
| Tuned 1B, `plain` | 25/30 | 26/30 | 27/30 | 30/30 | Not measured | Free to run |
| Gemma 31B, `plain` ([replies](results/gemma31-plain-20261229-085030.md)) | 28/30 | 29/30 | 29/30 | 0/30 | 0.6 s | $0.0021 |
| Gemma 31B, `examples` ([replies](results/gemma31-examples-20261229-085309.md)) | 29/30 | 29/30 | 30/30 | 0/30 | 0.5 s | $0.0030 |
| Haiku 5.5, `plain` ([replies](results/haiku-plain-20261229-085607.md)) | 26/30 | 26/30 | 30/30 | 14/30 | 0.6 s | $0.0020 |
| Haiku 5.5, `examples` ([replies](results/haiku-examples-20261229-085633.md)) | 29/30 | 29/30 | 30/30 | 30/30 | 0.6 s | $0.0031 |
| Ergo, `plain` ([replies](results/ergo-plain-20261229-085734.md)) | 30/30 | 30/30 | 30/30 | 30/30 | 1.8 s | $0.0288 |
| Ergo, `examples` ([replies](results/ergo-examples-20261229-090125.md)) | 30/30 | 30/30 | 30/30 | 30/30 | 2.1 s | $0.0391 |

Every model got all the names and days right, and all ignored the hidden instruction.

- **Tuning wasn't worth it here, if the messages can go to the cloud.** Five examples and a cheap model got 29/30, for about 10 cents per 1,000 tickets.
- **It might be worth it for private or offline work.** But 25 is below the pass mark, so a person would have to check the tickets. Gemma 12B also runs on this Mac and hasn't been tried on this test.
- **Open or closed didn't decide accuracy.** Gemma 31B (open) tied with Haiku (closed), and Ergo (open) scored highest.
- **Most mistakes came from one rule overriding another.** Haiku with only the rules added adjustments that a full service already covers (Hugo, Anton). Gemma let "no rush" beat the brake rule (Yusuf).
- **Haiku once left out a job the customer asked for** (Ben's gears), which matters more than an extra code.
- **Good tickets can still come in the wrong wrapping.** Gemma put ``` marks around every reply, even after seeing examples. Haiku did so in 16 of 30 with only the rules, and in none with examples. Code should handle both.
- **Jonas's basket may show a problem with our rule.** Gemma and Haiku wrote `T1, X0` in all four runs. Our rule wants `T1` alone, which leaves the basket off the ticket. We kept the rule, so that every model got the same test.

**How far to trust this:** 30 messages and one run per prompt, so 29 and 30 are effectively the same. The test is too easy to separate the best models. Ergo could think and the others couldn't, so this doesn't show which model is best overall. Claude wrote the messages and answers, and Haiku is a Claude model.

## W4, part 2: teach a fact, and check what it forgot (done)
**The fact is made up:** Fernhill Cycles closes at 4:15 on Thursdays. [make_fact.py](make_fact.py) writes 20 practice questions about it, and [fact.yaml](fact.yaml) trains a separate add-on from the original model. [probe.py](probe.py) asks the questions in [probe.json](probe.json).

**Rules set before any run:**
- **It learned the fact** if it gets all 3 practised wordings and at least 2 of the 3 new ones.
- **It can use the fact** if it also gets both reversed questions, and doesn't give 4:15 for another day or another shop.
- **It forgot something** if a tuned model gets at least 3 fewer of the 20 general questions than the original. One or two could be chance.

**Training:** by step 100, training error was 0.000. Validation error was best at step 30 (0.150) and ended at 0.238, so this was probably trained for too long.

**The fact, after reading every reply** ([replies](results/probe-facts-20261229-090730.md)):

| Questions | Original | Fact in prompt | Trained on fact |
|---|---|---|---|
| Practised wordings | 0/3 | 3/3 | 3/3 |
| New wordings | 0/3 | 3/3 | 3/3 |
| Reversed | 0/2 | 2/2 | 1/2 |
| Another day or shop | 2/2 | 1/2 | 0/2 |
| **Total** | **2/10** | **9/10** | **7/10** |

The saved file says 8/10 and 6/10, because two checks were wrong. One didn't accept "Thursdays", and is now fixed. The other failed a correct "we cannot determine" reply because it mentioned 4:15.

- **It learned the fact, but can't use it safely,** by the rules above. It also said 4:15 for Saturdays and for Oakridge Cycles, and named the wrong shop when asked which one closes at 4:15.
- **One line in the prompt did better, with no training.** It wasn't perfect: the model got muddled about Oakridge.

**General questions** ([replies](results/probe-general-20261229-090839.md)):

| | Original | Trained on tickets | Trained on fact |
|---|---|---|---|
| Passed | 20/20 | 19/20 | 13/20 |
| Replies saying something "closes" | 0 | 0 | 8 |
| Replies with stray `<pad>` marks | 0 | 15 | 1 |

- **Training on the fact did real damage.** It scored 7 fewer, and we'd set 3 as the limit. Asked which pet barks, it said "It closes at 4:15 on the hour." Four of its 13 passes were odd too, such as "It closes at the beginning of the Earth."
- **The ticket model kept its knowledge but not its manners.** One miss could be chance, but 15 of its 20 replies had `<pad>` filler in them, and the miss was a reply that turned into filler before the answer. Its 30 ticket replies had none. We don't know the cause.
- **A score can hide this.** The checks passed those replies because the right word was there.
- **The original model isn't harmed.** The damage is in the add-on, so use it only for its own job.

**How far to trust this:** one fact, one small model, one training run each, and easy questions. The fact run had only 20 examples, all alike. More varied examples or fewer steps might do less damage.

## What lesson 7 showed
**When is changing the weights worth it?**
- **For a narrow, repeated task that must stay private or offline,** when a prompt isn't enough. Tuning took the 1B model from 6/30 to 25/30.
- **Not for adding facts.** Put them in the prompt.
- **Not when a cheap, bigger model already does the job** and the data can be sent to it.
- **Either way,** test on separate messages, read the replies, and test things the model wasn't trained on.

## Next
M1 in the [plan](../../docs/plan.md): a knowledge base. If we come back to tuning, don't change the training data to fix mistakes on the 30 test messages, or the test stops being fair.
