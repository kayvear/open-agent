# Lesson 7: change the weights

**Question:** when is changing a model's weights worth it? **Started:** 2026-12-28. The sessions are W1–W4 in the [plan](../../docs/plan.md), and the setup is in [ADR 0002](../../docs/adr/0002-fine-tuning-setup.md). For the basics, see [how models work](../../docs/how-models-work.md).

## W1: look inside (in progress)
[inspect_model.py](inspect_model.py) loads Gemma 3 1B and can damage it in memory by adding random noise. I ran everything below. **Still to run:** `damage --layer 0`.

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

### What I learned so far
- **The early layers mattered most,** probably because every later layer relies on them.
- **Exact answers broke before fluent English,** and the wrong ones sounded just as confident.
- **One average score can hide a real problem.** Surprise barely rose while two of three answers went wrong.

### How far to trust this
One short passage, one set of noise and three questions. Small differences between layers may be chance.

## Next
Run `damage --layer 0`, then W2: score the untouched model on shop tickets.
