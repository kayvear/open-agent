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

## Next
W4: compare with Gemma 31B, Ergo and one closed model, using the same test. Check the closed model's price first. Don't change the training data to fix these five messages, or the test stops being fair.
