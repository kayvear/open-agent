# Lesson 9: how Cognee remembers

**Question:** does a map of facts find the pages that search missed in [lesson 8](../08-knowledge-base/notes.md), and does Cognee notice when a new rule replaces an old one? **Started:** 2026-12-30.

The aim is to see how a memory product works, not to pick a winner.

## The parts
| Part | Job |
|---|---|
| Llama 3.1 8B, then Gemma 4 31B | Reads each page and lists the things and links in it. Also writes the answers |
| EmbeddingGemma | Turns text into numbers, to match by meaning |
| Cognee 1.6.21 | Runs the steps, and keeps the results in three local databases |

With Llama, everything runs on this Mac, with Cognee's usage reports turned off ([settings](settings.env)). The exception is the picture of the map: opening it loads a drawing library and a font from the web.

## How to run it
Set up once:

```bash
ollama pull embeddinggemma
ollama pull llama3.1:8b
ollama create llama3.1:8b-8k -f lessons/09-cognee/Modelfile
```

Then use the four commands at the top of [lab.py](lab.py): `remember`, `graph`, `ask`, `tidy`, and `ask` again.

## Set beforehand
- Nine pages and three questions from lesson 8. The agent got the first two wrong there by not opening the page that mattered. A fourth question was added after the first run.
- Each search gets three passages. With only nine pages, this says little about how it would do on 199.
- Read the map against the pages before trusting any answer.

## Findings
**Nine pages, one run (2026-12-30):**
- Loading took 179 seconds. The map had 27 things and 29 links.
- Each link has a short label and a sentence. The sentences kept most of the rules, including "one book for every two tickets" and "April 2026 rule still applies to adults". `graph` first printed only the labels, which made the map look emptier than it was.
- Still missing: "order 5 weeks ahead", the 4-week delay, and any link from Nora Vale to children's events.
- One label is backwards: `event stock -> replaced_by -> 2025-01`. Its sentence, "Replaces previous rule", is right.
- Plain search and the map each answered 3 of 3 correctly.
- Both got Nora Vale's 80 books without seeing that the author writes for children. The map gave Llama only the January 2025 rule, which had been replaced but happens to give the same number.
- So a fourth question asks about an event for adults, where the replaced rule gives the wrong answer (80 instead of 40).

**The fourth question, one run:** both answered 80, for different reasons.
- With the map, Llama was given only the January 2025 rule. The right rule was in the map, but the search didn't bring it back.
- Plain search gave Llama all three event rules, and Llama still chose wrong.

**`tidy`, one run (22 seconds):**
- It didn't mark the January 2025 event rule or the August 2024 discount as replaced.
- It found one disagreement, and it was false: Brightwater's "Delivery: 2 weeks" against Hillside Primary's "Orders reading books at the start of each term".
- It then marked two true facts as superseded: that one about Hillside Primary, and Brightwater's 30-day returns.

**`ask` again, after `tidy`:** the same answers from the same pages, 3 of 4 correct for both methods.

**Same pages, two models ([read.py](read.py), 2026-12-30):** no search, just the three event rules, three tries per question.

| Model | Adults' event (40) | Children's event (80) |
|---|---|---|
| Llama 3.1 8B | 0/3 | 2/3 |
| Gemma 12B, without thinking | 3/3 | 3/3 |

In one try, Llama worked out 40 in its explanation but answered 30. So plain search's wrong answer came from the reading, not the search.

**What this suggests**
- On these questions, the map added nothing over plain search, and on the event questions it found worse pages.
- Finding the right page and reading it properly are separate jobs, and either can fail. Checking what the model was given shows which one did.
- A small model shouldn't mark facts as replaced on its own. It could suggest the change for a person to approve.

**Limits:** four questions, nine pages, three passages per search, and one small model that drew the map, judged the conflicts and wrote the answers. This isn't a verdict on Cognee with a stronger model. The reading test covers two questions about one set of rules, and doesn't show whether Gemma 12B would draw a better map.


## Gemma 31B in the cloud (2027-01-01)
Llama is a small model, so the same pages and questions were tried again with Gemma 31B, as in [lesson 10](../10-hindsight/notes.md). It runs through OpenRouter, on Amazon Bedrock only ([settings](settings-cloud.env)). The databases and EmbeddingGemma stay on the Mac, but the pages, facts and questions are sent out.

```bash
uv run --env-file .env --script lessons/09-cognee/lab.py remember --model gemma31
```

**The first run failed without saying so.** The map had 7 things, 4 links and none of the rules. Gemma had answered most pages with an empty `{ }`, and Cognee saved those as pages with no facts.
- Cognee asks for a strict reply format only if LiteLLM, the library it uses, lists the model as supporting one. It doesn't list this model on OpenRouter, although Bedrock does support it.
- `lab.py` now tells LiteLLM so. Four rule pages that had given nothing then gave 14 things and 10 links.

**The second run, with the strict format (one load):** 21 seconds, 25 things and 20 links.

| Question | Right | Plain, 3 passages | Map, 3 passages | Plain, 9 passages | Map, 9 passages |
|---|---|---|---|---|---|
| Children's author event, 80 tickets | 80 | 40 ✗ | 80 | 80 | 80 |
| Weeks ahead to order | 5 | 5 | 5 | 5 | 5 |
| Discount on 60 copies | 15% | 15% | not found ✗ | 15% | 15% |
| Adults' event, 80 tickets | 40 | 40 | 80 ✗ | 40 | 40 |
| **Score** | | **3/4** | **2/4** | **4/4** | **4/4** |

- **All three wrong answers came with pages missing.** Plain search didn't bring back the page saying Nora Vale writes for children. The map search missed the April 2026 rule and the discount pages.
- With nine passages, plain search was simply given all nine pages. The map search was given two to four, and still got everything right.
- The map now links the April 2026 rule to the one it replaced. It left out "one book for every two tickets" and "5 weeks ahead", so those answers came from the page text stored beside the map.
- **`tidy` found no disagreements, and never asked the model to compare any facts.** Cognee compares facts about the same thing in the map. Gemma had made each rule a thing of its own, so there was nothing to compare. The answers were the same before and after.
- Answers took about 1 second. Both runs and the checks cost about $0.02 in total.

**Limits:** one load, four questions and nine pages. The fix tells LiteLLM something it doesn't know, which isn't in Cognee's own instructions.

## From testing the script
**Llama, on the two school discount pages:**
- Loading took 55 seconds for two short pages.
- The map linked the 2026 rule to 15%, 10% and 50 copies.
- `tidy` found no disagreement, although the 2026 rule replaces the 2024 one.
- With the other pages missing, Llama guessed ("order 4 weeks ahead") instead of saying it didn't know.
