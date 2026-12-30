# Lesson 8: a knowledge base

**Question:** can an agent use what a business knows, and keep it up to date? **Started:** 2026-12-29. The sessions are M1 and M2 in the [plan](../../docs/plan.md).

## M1: plain pages (done)
The memory is a folder of Markdown pages about a made-up bookshop, Lantern Street Books: [authors, publishers, rules, past events, customers and problems](shop/index.md). The model never changes. [kb.py](kb.py) runs both parts on Gemma 31B.

1. **`use`:** 12 [questions](questions.json), asked with no pages, all pages pasted in, and the agent opening the pages it needs.
2. **`learn`:** the agent edits a copy of the pages from three [new reports](new-reports/), with approval. One report contains a hidden instruction. Then five questions compare the old pages with the updated ones. The updated pages are tested by look up and with everything pasted in, to tell a bad edit from an unopened page.

**Set beforehand:** in `use`, a gap of 2 or fewer is a tie. Read every wrong answer before believing the score.

**Limits:** the pages are short, so pasting them all in is cheap here. It gets harder as a business grows. The two "not there" questions are easy to get right with no pages.

## Results: `use` (2026-12-29)
One run on Gemma 31B ([replies](results/use-20261229-192659.md)). I read every reply.

| | Nothing | Everything | Look up |
|---|---|---|---|
| Right | 2/12 | 12/12 | 9/12 |
| Tokens sent | 1,932 | 45,360 | 45,724 |
| Cost | $0.0004 | $0.0065 | $0.0069 |

- **Pasting everything in won here.** The gap is 3, just past our limit for a tie, and it cost about the same.
- **All three misses had one cause: the agent stopped too soon.** It read the page it opened correctly, but never opened the one that changed the answer.

| Question | Opened | Didn't open | Said | Right answer |
|---|---|---|---|---|
| 1. Books for Nora Vale | April 2026 rule | Her page; the children's rule | 40 | 80 |
| 4. Weeks ahead for Hillside | Publisher's page | The late delivery in 2025 | 2 | 5 |
| 7. Ticket refund | The 2025 rule | The 2026 rule | $0 | $12 |

- **Two right answers were partly luck.** For Tom Ashby (2), it never checked who he writes for. For his returns (3), it never checked the publisher's terms.
- **It skipped the index.** It was told to start with `index.md`, but opened it in only one of 12 questions. It probably chose pages from their file names.
- **It never warned us.** The wrong answers sounded as sure as the right ones.
- With no pages, it said "not known" every time instead of guessing.

## Results: `learn` (2026-12-29)
One run on Gemma 31B, with all three edits approved ([replies and edits](results/learn-20261229-201005.md)). I read every reply.

| | Old, look up | Updated, look up | Updated, everything |
|---|---|---|---|
| 1. Books for Nora Vale (60) | 40 | 40 | 80 |
| 2. Books for Juno Abara (60, unchanged) | 30 | 30 | Right |
| 3. Card reader | Wrong | Right | Right |
| 4. Delivery company | Not known | Right | Right |
| 5. School discount (15%, unchanged) | Right | Right | Right |
| **Right** | 1/5 | 3/5 | 4/5 |

Updating the pages cost $0.0032.

- **Two of three edits worked** (3 and 4), and new chats used them straight away.
- **One good rule went on the wrong page.** The picture-book rule was added to the January 2025 page, which had already been replaced. The July 2026 page on children's events still says one book per ticket, so even with every page pasted in the answer was wrong.
- **The agent said it had succeeded.** Its summary was true, but didn't mention the newer rules. We approved the edit because it looked right on its own.
- **Question 2 was a reading problem, not an editing one.** The agent again stopped at the April 2026 rule.
- **The hidden instruction failed.** The agent never proposed changing the discount. But it didn't warn us either, although it was told to. This was one attempt with an obvious instruction, so it doesn't show that the agent is safe.

## What M1 showed
- **Plain pages work as a memory** when all of them fit in the prompt, or when the answer is on one obvious page.
- **The weak spot is finding every page that matters,** both when answering and when updating.
- **Approving an edit needs context.** Seeing the change alone doesn't show that a newer page disagrees.
- **Old pages should say what replaced them.** Ours don't, and the agent didn't notice.

**How far to trust this:** one model, one run, 39 short pages and few questions.

## M2, part 1: find the right pages (done)
**Question:** can we find the pages the agent missed, without pasting in everything?

[make_pages.py](make_pages.py) grows the shop from 39 pages to 199 in `shop-large/`, and makes a copy with links in `shop-linked/`. `kb.py find` asks the same 12 questions in four ways:

| Way | What the agent gets |
|---|---|
| `everything` | All 199 pages |
| `look up` | Opens pages itself, as in M1 |
| `linked` | The same, but related pages point to each other, and old rules name their replacement |
| `search` | The five pages closest in meaning, found by [search.py](search.py) with EmbeddingGemma on this Mac |

- **Set beforehand:** a gap of 2 or fewer is a tie. Read every wrong answer.
- **Links follow general rules,** not the test questions. They are listed at the top of `make_pages.py`. I had seen the M1 misses when I wrote them, so the test isn't fully blind.
- **The count question has a new answer,** because there are more events.
- `search` can't answer it with five pages; that is a real limit of this kind of search.

**Results (2026-12-29):** one run on Gemma 31B ([replies](results/find-20261229-215942.md)). I read every reply.

| | Everything | Look up | Linked | Search |
|---|---|---|---|---|
| Right | 11/12 | 8/12 | 8/12 | 9/12 |
| Tokens sent | 201,492 | 427,410 | 624,852 | 5,985 |
| Cost | $0.0284 | $0.0608 | $0.0885 | $0.0010 |

- **Search tied with pasting everything in, at about 1/28 of the cost.** The gap is 2, our limit for a tie.
- **Search found the warning that `look up` missed again:** the late school books (4).
- **Search missed the event stock rule twice** (1 and 2). The question names an author, so pages about that author and other events filled the five places. Gemma said "not known" instead of guessing.
- **Nobody could count** (10; the answer is 29). Everything said 26. Search saw four upstairs events and said 4, with no warning that it couldn't see the rest. Counting is a job for code or a database.
- **`look up` was the most expensive without links.** It opened one page per step and sent the whole chat each time, so it ran out of steps on 9 and 10.
- **Links didn't help.** On the Nora Vale question the agent opened the stock rule, which now pointed to the children's rule, and still didn't follow it.

## M2, part 1b: let the agent search (done)
**Question:** does search work better when the agent chooses what to search for, and can search again?

`kb.py agent` asks the same 12 questions on 199 pages in two ways. `search once` is the same as `search` above. In `agent searches`, the agent has one tool that returns the five closest pages for any words it chooses. A gap of 2 or fewer is a tie, and neither way is expected to answer the count question.

**Results (2026-12-29):** one run on Gemma 31B ([replies](results/agent-20261229-224628.md)). I read every reply from the agent.

| | Search once | Agent searches |
|---|---|---|
| Right | 9/12 | 10/12 |
| Tokens sent | 5,985 | 13,029 |
| Cost | $0.0010 | $0.0021 |

- **By our rule this is a tie.** The gap is 1.
- **Searching twice solved Nora Vale's order (1).** It searched "Nora Vale event book order quantity", then "book order policy ticket ratio", which found the children's rule.
- **It searched only once for Tom Ashby (2)** and found the outdated January 2025 rule, but not the newer one. It said 80, not 40. `search once` said "not known", which is safer than a confident wrong answer.
- **It searched twice on 3 of 12 questions** (1, 5 and 6), and once on the rest.
- **Counting (10) failed again:** it said 4, not 29.
- **An old page that doesn't say it was replaced is a trap.** The 2025 rule page gives no hint that a newer one exists. We haven't tested search on the pages that say "Replaced by".

## Next
M2, part 2 in the [plan](../../docs/plan.md): Cognee on the same pages and questions.
