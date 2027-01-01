# Lesson 10: how Hindsight remembers

**Question:** does Hindsight notice when a new rule replaces an old one, on the same pages [Cognee](../09-cognee/notes.md) struggled with? **Started:** 2027-01-01.

The aim is to see how a memory product works, not to pick a winner.

## The parts
| Part | Job |
|---|---|
| Llama 3.1 8B, then Gemma 4 12B, then Gemma 4 31B | Reads each page and lists the facts in it, combines facts into beliefs, and writes the answers |
| `bge-small-en-v1.5` | Turns text into numbers, to match by meaning |
| `hs-rerank-1` | Takes a second look at the search results and puts the most useful first |
| Hindsight 1.4.1 | Runs the steps, and keeps everything in a local PostgreSQL database |

Everything runs on this Mac except Gemma 31B, with Hindsight's tracing turned off ([settings](settings.env)). Gemma 31B runs in the cloud, through OpenRouter and on Amazon Bedrock only ([settings](settings-cloud.env)). The database and both search models stay on the Mac, but the pages, facts and questions are sent out.

Hindsight's [default model for Ollama](https://hindsight.ai/oss/developer/models) is Gemma 3 12B, which wasn't tested. Llama came first because lesson 9 used it with Cognee.

## How to run it
Set up Ollama's two models once:

```bash
ollama pull llama3.1:8b
ollama create llama3.1:8b-8k -f lessons/09-cognee/Modelfile
ollama pull gemma4:12b
```

Then use the three commands at the top of [lab.py](lab.py): `remember`, `show` and `ask`. Add `--question N` to ask just one question. The first run also downloads Hindsight (about 2 GB) and its two search models (about 400 MB).

Gemma 31B needs the OpenRouter key from `.env`. The same goes for `show` and `ask`:

```bash
uv run --env-file .env --script lessons/10-hindsight/lab.py remember --model gemma31
```

## Set beforehand
- The same nine pages and four questions as lesson 9, in the same order.
- Each question is asked in two ways. In "search, then answer", Hindsight finds facts and the model answers from them, with the same instructions Cognee used. In "answers by itself", Hindsight does its own searching and writes the answer.
- Read the facts and beliefs against the pages before trusting any answer.

## Findings
**Llama 3.1 8B, loading nine pages (2027-01-01):**
- The first try was stopped after 1 hour 45 minutes. Hindsight sets no length limit on the background step that builds beliefs, and its requests kept running into a 15-minute timeout.
- With a limit of 2,000 tokens, loading took 830 seconds (179 with Cognee). It gave 27 facts and 23 beliefs.
- The facts were mostly right, and the dated pages kept their dates.
- The beliefs were worse. "One book for every two tickets" was merged into the children's rule, "one book for every ticket", so no belief held the current rule for adults.
- The replaced January 2025 rule stayed as a belief of its own, marked valid. So did the replaced 10% discount.
- The belief about Brightwater's 4-week delay was built from five facts, including the refund policy and the old event rule.
- "April 2026 rule still applies to adult events" never became a belief, because that step hit the length limit added above.

**Llama's answers, two rounds on the same memory:**

| Question | Right | Search, round 1 | Search, round 2 | By itself, round 1 | By itself, round 2 |
|---|---|---|---|---|---|
| Children's author event, 80 tickets | 80 | 80 | 80 | 80 | 40 ✗ |
| Weeks ahead to order | 5 | 5 | 4 ✗ | 5 | 5 |
| Discount on 60 copies | 15% | 15% | 10% ✗ | 10% ✗ | 15% |
| Adults' event, 80 tickets | 40 | 80 ✗ | 40 | 80 ✗ | 80 ✗ |
| **Score** | | **3/4** | **2/4** | **2/4** | **2/4** |

- Round 1 left the dates out of what the model was given in the search test, which was a mistake in the script. Round 2 added them. They helped with the adults' event, but two other answers went wrong.
- Nothing changed between rounds for "by itself", and two of its four answers still changed.
- Each search returned all 50 facts and beliefs, so the right fact was always there. The wrong answers came from the reading, not the search.
- Answering by itself took 43 to 63 seconds a question.

**Gemma 4 12B, loading the same pages (one run):**
- The first try failed on the first page. Gemma listed the facts correctly, then kept adding repeats until it hit the length limit. Replaying that request five times, with a shorter limit, gave one more runaway. `remember` now tries a page up to three times, and the limit for each reply was lowered from 8,000 tokens to 3,000.
- The second try loaded all nine pages in 709 seconds, with nothing failing. It gave 20 facts and 22 beliefs.
- The facts about the rules were better than Llama's. One says "order one book for every two tickets sold, replacing the January 2025 rule". Brightwater's 2-week delivery and 30-day returns were missed, and two facts were just leftover labels.
- The beliefs still went wrong. Five facts about events and school discounts were joined into one belief, which says the children's rule replaced the January 2025 rule. "One book for every two tickets" was lost again. Another belief is only a piece of broken text.

**Gemma's answers, one round in two parts:** the first part stopped at a 20-minute limit. The last two questions were asked again on the same memory, one at a time.

| Question | Right | Search, then answer | By itself |
|---|---|---|---|
| Children's author event, 80 tickets | 80 | 40 ✗ | 80 |
| Weeks ahead to order | 5 | 5 | 5 |
| Discount on 60 copies | 15% | 15% | 15% |
| Adults' event, 80 tickets | 40 | 40 | 40 |
| **Score** | | **3/4** | **4/4** |

- Gemma got the adults' event right both ways, although no belief held the rule. Answering by itself, it joined two facts: the April 2026 rule still applies to adults, and that rule is one book for every two tickets.
- For the discount, it used the 2026 rule instead of the 2024 one, and checked that the school has no unpaid invoice.
- Its one wrong answer was the children's event, where search gave it the right rule and it still answered 40.
- Search took 8 to 11 seconds a question, and Hindsight answering by itself took about two minutes.

**Gemma 4 31B in the cloud (one load, one round):**

| Question | Right | Search, then answer | By itself |
|---|---|---|---|
| Children's author event, 80 tickets | 80 | 80 | 80 |
| Weeks ahead to order | 5 | 5 | 5 |
| Discount on 60 copies | 15% | 15% | 15% |
| Adults' event, 80 tickets | 40 | 40 | 40 |
| **Score** | | **4/4** | **4/4** |

- Loading took 117 seconds and gave 24 facts and 22 beliefs. Search took about 1 second a question, and Hindsight answering by itself took 5 to 6.
- The whole run cost about $0.03, going by the change in the key's total on OpenRouter, which takes a while to catch up.
- **The beliefs were right this time.** They kept "one book for every two tickets" and the children's rule apart, and said the one-book-per-ticket rule "was replaced in April 2026". The discount belief gives the new rule and what it was before.
- The old rules weren't marked as out of date. Every fact still says "valid", including the January 2025 rule, so the model has to work out which one counts.
- One small loss: Nora Vale's 45 minutes for signing was kept as a fact, but Hindsight threw out the belief because it pointed to a fact that wasn't there.

**Why it's slow on the Mac:** the January rule page has 24 words. To pull out its facts, Gemma read about 2,900 tokens, nearly all of them Hindsight's instructions, and wrote 93. Comparing new facts with old beliefs is a separate request, and one of those was about 3,900 tokens.

**What this suggests**
- With both local models, Hindsight saved the new event rule as a fact, then lost it when it combined facts into beliefs. Gemma 31B kept it. So the trouble came from the small models or their short length limits, more than from Hindsight's approach.
- Keeping the original facts matters. Gemma 12B found the right rule there after its beliefs had lost it.
- The model matters a lot. Answering by itself, Llama scored 2/4 twice, and both Gemmas scored 4/4 in one round.
- The trade is privacy. The model that handled this best was the one that needed the pages sent out.
- With a small local model, a person should still approve which rules are out of date. One good run with Gemma 31B isn't enough to drop that check.

**Limits:** nine pages, four questions, one load per model, and one round of questions for each Gemma. Neither local model is Hindsight's default, and both ran with much lower length limits than its docs suggest, which stopped one of Llama's facts from being processed. Gemma 31B had more room (16,000 tokens, against 2,000 to 3,000), so its better result could come from the model, the room, or both. Every search returned everything stored, so this says nothing about search on a larger set of pages. Four easy questions can't show where Gemma 31B would start to fail.
