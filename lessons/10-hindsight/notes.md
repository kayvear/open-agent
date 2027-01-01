# Lesson 10: how Hindsight remembers

**Question:** does Hindsight notice when a new rule replaces an old one, on the same pages [Cognee](../09-cognee/notes.md) struggled with? **Started:** 2027-01-01.

The aim is to see how a memory product works, not to pick a winner.

## The parts
| Part | Job |
|---|---|
| Llama 3.1 8B, then Gemma 4 12B | Reads each page and lists the facts in it, combines facts into beliefs, and writes the answers |
| `bge-small-en-v1.5` | Turns text into numbers, to match by meaning |
| `hs-rerank-1` | Takes a second look at the search results and puts the most useful first |
| Hindsight 1.4.1 | Runs the steps, and keeps everything in a local PostgreSQL database |

The models all run on this Mac, with Hindsight's tracing turned off ([settings](settings.env)).

Hindsight's [default model for Ollama](https://hindsight.ai/oss/developer/models) is Gemma 3 12B, which wasn't tested. Llama came first because lesson 9 used it with Cognee.

## How to run it
Set up Ollama's two models once:

```bash
ollama pull llama3.1:8b
ollama create llama3.1:8b-8k -f lessons/09-cognee/Modelfile
ollama pull gemma4:12b
```

Then use the three commands at the top of [lab.py](lab.py): `remember`, `show` and `ask`. The first run also downloads Hindsight (about 2 GB) and its two search models (about 400 MB).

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

**Gemma's answers, one round, stopped at a 20-minute limit:**

| Question | Right | Search, then answer | By itself |
|---|---|---|---|
| Children's author event, 80 tickets | 80 | 40 ✗ | 80 |
| Weeks ahead to order | 5 | 5 | 5 |
| Discount on 60 copies | 15% | 15% | not reached |
| Adults' event, 80 tickets | 40 | not reached | not reached |

Four of the five answers were right. Search took 9 to 11 seconds a question, and Hindsight answering by itself took about two minutes. The adults' event is the question that depends most on the old rule being recognised, so this doesn't show whether Gemma gets past it.

**Why it's slow:** the January rule page has 24 words. To pull out its facts, Gemma read about 2,900 tokens, nearly all of them Hindsight's instructions, and wrote 93. Comparing new facts with old beliefs is a separate request, and one of those was about 3,900 tokens.

**What this suggests**
- With both models, Hindsight saved the new event rule as a fact, then lost it when it combined facts into beliefs. The original facts were kept, so the right rule could still be found.
- The model matters a lot. Gemma kept "replacing the January 2025 rule" in its facts, and Llama didn't.
- As with Cognee, a small local model shouldn't decide on its own which rules are out of date. It could suggest the change for a person to approve.
- One round of four questions says little. With Llama, answers changed between rounds on the same memory.

**Limits:** nine pages, four questions, one load per model, and Gemma's questions unfinished. Neither model is Hindsight's default, and both ran with much lower length limits than its docs suggest, which stopped one of Llama's facts from being processed. Every search returned everything stored, so this says nothing about search on a larger set of pages. This isn't a verdict on Hindsight with a stronger model.
