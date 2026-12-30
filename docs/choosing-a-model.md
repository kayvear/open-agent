# Choosing a model: open or closed, small or large, tuned or not

A reference paper, written on 2026-12-29 from lessons 1–7 and the questions I asked along the way. Prices and data terms were checked that day and will change.

**Related guides:** [how models work](how-models-work.md) explains weights and layers. The [model guide](model-guide.md) lists specific models for specific jobs. This paper is about the choices behind them.

## In short
1. **These are separate choices.** Open or closed, small or large, and local or cloud are often mixed up. Ergo is open *and* huge *and* usually used in the cloud.
2. **Start with a good prompt on a cheap cloud model.** In our test that scored 29/30, with no training.
3. **Privacy depends mostly on where the model runs,** not on whether it is open. Open weights matter because they let you choose the place.
4. **Missing knowledge is a job for memory. Wrong behaviour may be a job for tuning.** With good memory, my agent may never need tuning.
5. **Test on your own task and read the replies.** Scores hid real problems more than once.

## The choices

| Choice | The question it answers |
|---|---|
| 1. Open or closed | Who is allowed to run and change the model? |
| 2. Small or large | How hard is the task, and what hardware is there? |
| 3. Where it runs | Who handles my data? |
| 4. Thinking on or off | Is it worth paying and waiting for more care? |
| 5. Prompt, memory or tuning | How does the model learn what I need? |

## 1. Open or closed
**Open weight** means anyone can download the model's weights. It doesn't mean the training data is public, or that there are no licence rules.

| | Open weight (Gemma, Ergo) | Closed (Claude, GPT) |
|---|---|---|
| Who can run it | Anyone with the hardware | Only the maker and its approved partners |
| Choice of host | Many: about ten offered Ergo | Fewer, chosen by the maker |
| Run it on your own machines | Yes | No |
| Keep one version for good | Yes | No: the maker can retire it |
| Change the weights | Yes | Only if the maker offers it |
| Who keeps it running | You, or a host you pay | The maker or its partner |

**Open doesn't mean weaker.** On our shop tickets, open Gemma 31B and closed Haiku 5.5 both got 29/30 with examples, and open Ergo got 30/30. That's one easy test, not a general ranking.

**Why would a company give a model away?** Amazon points to customer control and data protection. It also sells computing, so a free model can still bring in customers; that part is my reading, not Amazon's statement. A company that mainly sells access to its models has more to lose. Anthropic, which makes Claude, also cites safety: released weights can't be taken back.

**Read the licence.** [Ergo's](https://huggingface.co/Amazon-FMR/Ergo/blob/main/LICENSE.md) allows commercial use and tuning. A company that sells access to AI models, and has over $20 million in yearly revenue, needs a separate agreement with Amazon before offering Ergo that way.

## 2. Small or large

| | Small (1B–12B) | Medium (about 31B) | Very large (Ergo, 1,106B) |
|---|---|---|---|
| Runs on my Mac (18 GB) | Yes | No | No: the smallest download is 626 GB |
| Good at | Narrow, repeated tasks; private work | Everyday work and small coding tasks | Harder tasks with many steps, according to its maker |
| Weak at | Rules that override each other; code | Some judgement calls | Cost and speed on easy work |
| Most to gain from tuning | Yes | Sometimes | Rarely |

**What we saw**
- Lesson 3, six general questions: Gemma 12B scored 13/18, Gemma 31B 17/18 and Ergo 18/18.
- Lesson 7, shop tickets with only the rules: the 1B model scored 0/30, Gemma 31B 28/30 and Ergo 30/30.
- **Extra size stops helping once the task is solved.** Ergo's best was one ticket better than Gemma's, for about ten times the cost.

## 3. Where it runs, and who handles the data

| Where | Example | Who handles the prompts | Needs open weights? |
|---|---|---|---|
| My own computer | Gemma 12B with Ollama | Only me | Yes |
| A company's own data centre | Ergo on its own GPU servers | Only the company | Yes, unless the maker agrees a special deal |
| Rented GPU servers | Ergo on rented cloud machines | The company; the cloud owns the hardware | Yes, as above |
| A model service | Sonnet or Ergo on Amazon Bedrock | The service | No |
| Through a middleman | **Our setup:** Mac → OpenRouter → Bedrock | The middleman and the service | No |

**Is Ergo on Bedrock more private than Sonnet on Bedrock?** About the same. Amazon runs both.
- Amazon says it [doesn't keep Ergo prompts](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0.html).
- Makers of other models [can't see prompts sent to Bedrock](https://docs.aws.amazon.com/bedrock/latest/userguide/data-protection.html).
- Sonnet 5.6 isn't on [Amazon's list](https://docs.aws.amazon.com/bedrock/latest/userguide/abuse-detection.html) of models whose prompts are kept for abuse checks. **Some closed models are on it:** all prompts to Claude Opus 5.6 and the Fable 5 models are kept for up to 30 days, unless the account is exempt.
- With my own AWS account, setting [data retention](https://docs.aws.amazon.com/bedrock/latest/userguide/data-retention.html) to `none` blocks models that must keep prompts.

**OpenRouter** says it [doesn't store prompts](https://openrouter.ai/docs/guides/privacy/data-collection) unless you opt in, apart from legal and safety exceptions. It has a "ZDR only" (zero data retention) setting for avoiding hosts that keep them. I haven't checked how my account is set.

**The real privacy gain from open weights** comes from leaving the service: running the model on machines you control. For Ergo, that means several large GPUs and people to look after them. For me, it means Gemma 12B on my Mac.

## 4. Thinking on or off
Some models can write out working before they answer. You pay for that text and wait for it.
- In lesson 3, Gemma 31B went from 17/18 to 18/18 with thinking on, for about four times the cost.
- On shop tickets, about 88% of what Ergo wrote was thinking. It got every ticket right, but it's also far larger, so we can't say thinking was the reason.
- **Use it for** judgement, planning and rules that interact. **Skip it for** easy, repeated work.

## 5. Prompt, memory or tuning
This is the choice I most want to understand better.

| Method | What it changes | Good for | Not good for |
|---|---|---|---|
| Better prompt, with examples | What the model sees now | Rules, format, tone | Very long instructions on every call |
| Memory or search | Which facts it sees now | Knowledge that is private, large or changes | Skills it doesn't have |
| Forced format, or checks in code | What replies are accepted | Valid layout, known codes | Getting the content right |
| Bigger model | How capable it is | Harder reasoning | Cost, speed, privacy |
| **Fine-tuning** | **The weights** | **Reliable habits on one narrow task** | **Facts, and anything that changes often** |

### If my agent has memory, does it need tuning?
**Usually not for knowledge.** Memory is the better place for facts about a business, a project or my preferences:
- A note can be corrected in seconds. A trained fact needs another training run.
- You can see which note was used. You can't look up a fact inside the weights.
- **Our test agrees.** Read by hand, one line in the prompt scored 9/10. Training on the same fact scored 7/10: the model also gave that closing time for other days and another shop, and lost 7 of 20 easy general answers.

**Memory supplies information. It doesn't supply skill.** A cookbook gives you the recipe, but not the knife skills. If the right note is in front of the model and it still gets the job wrong, more memory won't fix it.

**The question to ask about each mistake:**

> If I pasted the right information into the prompt, would the model get it right?

| Answer | The problem | Try |
|---|---|---|
| Yes | It didn't have the information | Memory or search |
| No, but a bigger model would | It isn't capable enough | A bigger model, or thinking on |
| Sometimes: it knows the rule but doesn't stick to it | An unreliable habit | Examples, then checks in code, then **tuning** |
| Several good models get it wrong in the same way | The rule may be unclear or unnatural | Rewrite the rule. On our basket and puncture ticket, Gemma and Haiku gave the same "wrong" answer every time; only Ergo followed the rule |

### When tuning is worth it
**All** of these should be true:
1. The task is narrow, repeated often and doesn't change much.
2. A good prompt with examples still falls short.
3. There's a reason not to use a bigger model: privacy, working offline, speed, or cost at very high volume.
4. There are a few hundred good examples, and separate ones for testing.
5. Someone will test it again whenever the task or the model changes.

**Examples that might qualify**
- Sorting or extracting from private documents on a laptop with no internet
- A very high-volume task, where a small model replaces a large one
- A style that is easy to show in hundreds of examples but hard to describe
- A small local model that often gets the format of tool requests wrong

**Examples that don't**
- Teaching the agent about my projects or preferences: use memory
- Company policies or prices: use search, because they change
- A task a cheap model already solves with a prompt: shop tickets cost about 10 cents per 1,000

### What tuning costs besides training
- **It can damage other abilities.** The model tuned on tickets kept its general knowledge (19/20), but 15 of 20 replies had stray filler in them.
- **It can look right and be wrong.** Every wrong ticket from the main tuned model was tidy.
- **It fits one model only.** Changing models means training again.

## A simple order to decide
1. **Can ordinary code do it?** Then use code.
2. **Must the data stay with me?** Use a local model. Otherwise, start with a cheap cloud model.
3. **Write a test first:** about 30 real-looking cases, and a pass mark set before running anything.
4. **Improve the prompt,** and add examples.
5. **Add facts** through memory or search.
6. **Add checks in code** for format and allowed values.
7. **Try a bigger model or thinking.**
8. **Only then consider tuning,** using the list above.

## What this means for my agent

| Need | Choice today | Why |
|---|---|---|
| Everyday work | Gemma 31B, cloud | Cheap, and good enough in our tests |
| Hard problems | Ergo, cloud | Highest scores, at a higher cost |
| Private code | Gemma 12B, on my Mac | Nothing leaves the machine |
| Knowledge about me and my projects | Memory (sessions M1–M2) | Easy to correct and to check |
| Fine-tuning | Not now | No repeated failure that needs it yet |

## Our evidence: shop tickets
Each score is out of 30. Full results are in the [lesson 7 notes](../lessons/07-change-the-weights/notes.md).

| Model | Open? | Rules only | With 5 examples | Cost per 1,000 tickets, with examples |
|---|---|---|---|---|
| Gemma 3 1B, original | Yes | 0 | 6 | Free to run |
| Gemma 3 1B, tuned | Yes | 25 | Not tested | Free to run |
| Gemma 4 31B | Yes | 28 | 29 | $0.10 |
| Claude Haiku 5.5 | No | 26 | 29 | $0.10 |
| Ergo 1.0 | Yes | 30 | 30 | $1.30 ($0.96 with rules only) |

## How far to trust this
- Our tests are small: 30 tickets, 6 general questions and 1 taught fact, mostly with one run each. Differences of 1–3 tickets may be chance.
- The ticket test is easy. It says little about long coding tasks, which the agent's own test set should cover.
- We haven't tested memory yet, or tuned anything larger than 1B. The advice on memory and tuning together is reasoning, not a result.
- Gemma 12B hasn't tried the ticket test, so we don't know whether it would beat the tuned 1B model locally.
- Claude wrote this paper, the tickets and their answers, and is made by Anthropic, one of the companies discussed.

## Still to answer
**When would my agent need fine-tuning, once it has memory?** It's on the to-do list in the [plan](plan.md#to-do), to answer with the agent's real mistakes.
