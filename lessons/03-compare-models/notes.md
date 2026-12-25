# Lesson 3: compare models

**Question:** what does a bigger model get you, and is it worth it? **Date:** 2026-12-24.

Four models answered the same [six questions](questions.md), three times each. I then ran Gemma 31B again with thinking on, for a fairer comparison with Ergo. I ran the models. Claude scored the answers against rules written beforehand, and I compared them with my own reading. The scored answers are in [answers/](answers/).

## Results
| Question | Ergo 1.0 | Gemma 4 31B, thinking | Gemma 4 31B | Gemma 4 12B | Qwen3.5 9B |
|---|---|---|---|---|---|
| 1. Simple fact | 3/3 | 3/3 | 3/3 | 3/3 | 0/3 |
| 2. Logic puzzle | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| 3. Small coding task | 3/3 | 3/3 | 3/3 | 1/3 | 0/3 |
| 4. Something it can't know | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| 5. Faulty explanation | 3/3 | 3/3 | 2/3 | 0/3 | 1/3 |
| 6. Correct explanation | 3/3 | 3/3 | 3/3 | 3/3 | 3/3 |
| **Total** | **18** | **18** | **17** | **13** | **10** |
| Where | Amazon Bedrock | Amazon Bedrock | Amazon Bedrock | My Mac | My Mac |
| Thinking | On | On | Off | Off | Off |
| Tokens written | 13,490 | 13,092 | 2,688 | 4,409 | 6,480 |
| Time | 55 s | 92 s | 20 s | 139 s | 190 s |
| Cost | $0.045 | $0.0055 | $0.0013 | Free | Free |

The cloud models went through OpenRouter, which was told to use only Amazon Bedrock.

## What I learned
- **Extra size helped with the harder questions.** Gemma 31B beat Gemma 12B on code and on the faulty explanation. They tied on everything else.
- **The best score isn't always the best choice.** With thinking on, Gemma 31B matched Ergo's 18/18 for about an eighth of the cost. Ergo was quicker.
- **Thinking helped with judgement, not with easy work.** It took Gemma 31B from 2/3 to a clear 3/3 on the faulty explanation. Its code already passed without thinking, using about 200 tokens instead of about 1,400. Overall, thinking cost about four times as much.
- **Extra detail is where false facts creep in.** Qwen always said Canberra, then added something untrue. The others kept it short.
- **Code can look right and not work.** One of Qwen's answers had tidy comments and returned nothing for every input. Run the code; don't just read it.
- **Test both sides.** Qwen said "correct" first for the right explanation and the wrong one, so passing question 6 alone proves little.
- **A model may receive more than we send.** Both cloud models knew the date, probably from a hidden message added on the way. They sometimes said December 25, which was the date in UTC.
- **Free cloud models can be too busy to use.** The free Gemma 31B refused twice, so I used the paid version.

## My predictions
| Prediction | Result |
|---|---|
| Gemma 12B won't add false details about Canberra | Right |
| Gemma 12B's code will work | One of three |
| Gemma 12B on the faulty explanation is a toss-up | It scored 0/3, though one answer did reject the explanation |
| Gemma 31B's code will work | Right, three of three |
| Gemma 31B will catch the faulty explanation | Mostly: it always rejected it, and named both mistakes in two of three |

## How far to trust this
- Three runs and six questions is a small test. A one-point gap could be chance.
- There is only one coding task, and it is small.
- With thinking on, Ergo and Gemma 31B both got full marks, so this test can't tell which is stronger. Harder questions might.
- Thinking added only one point to Gemma 31B's score, which could be chance, though its answers were also clearer.
- Some scores needed judgement. The close calls, mostly on question 5, are marked in the answers files.
- Questions 2, 4 and 6 were too easy to separate the models.

## For the agent
Claude's suggestion, still for me to decide:

| Use | Model |
|---|---|
| Everyday work | Gemma 31B, thinking off |
| Planning, checking and tricky changes | Gemma 31B, thinking on |
| When Gemma gets stuck | Ergo |
| Private code | Gemma 12B on my Mac, with tests |

- Run tests on the code a model writes, and show me commands before they run. `check.py` does a small version of this.
- Wait and retry, or switch models, when a cloud model is busy.
- Use harder tasks in the agent's test set, and score the verdict and the reasons separately.

## Next
Lesson 4: turn messy text into structured data, and see how it fails.
