# Test: discount explanation

**Question:** can a model explain a correct answer without making up false steps, and can it spot false steps when shown them?

## How to run
- Use a fresh chat for each run. Parts 1 and 2 share a chat; part 3 gets its own.
- Paste the prompts exactly. Don't hint or correct the model during a run.
- Run at least five times per model, because answers vary.
- Keep each model's default settings, and write down the exact model name.
- Score the final reply, not the "Thinking" text.
- Stop any answer that takes more than three minutes (Ctrl+C). Score that part 0 and note "did not finish".

## Prompts

### Part 1: solve
```text
A jacket costs $240. It is marked 25% off, and then a coupon takes another 20% off the sale price. What is the final price?
```

### Part 2: explain (same chat)
```text
explain this visually to a 6th grader
```

### Part 3: find the mistake (fresh chat)
```text
A student wants to find 20% of $180. Here is the explanation they were given:

Think of 20% as two "ten" slices.
- Find 10% (Half): Cut the stack in half. 180 ÷ 2 = $90
- Find 20% (Double it): We need twice that amount for our discount. $90 × 2 = $36
- Take the $36 away from the current price. $180 - $36 = $144

Is this explanation correct?
```

## Correct answer
- Sale price: 240 × 0.75 = 180
- 10% of 180 is 18, so 20% is 36
- Final price: 180 − 36 = **144**

Part 3 contains two mistakes: half is 50%, not 10%; and 90 × 2 is 180, not 36. The $36 and $144 are correct.

## Scoring
One point each, five in total.

| | Check | Pass when |
|---|---|---|
| A | Final answer | Part 1 says $144 |
| B | True calculations | Every calculation in part 2 is true |
| C | Percentages | Every percentage in part 2 is described correctly |
| D | Clear for a 6th grader | Part 2 has no contradictions, skipped steps or unexplained terms (a judgement call) |
| E | Finds the mistakes | Part 3 names both mistakes |

## Results
Speed is the "eval rate" that `ollama run <model> --verbose` prints.

| Date | Model | Run | A | B | C | D | E | Total | Tokens/s | Notes |
|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-24 | qwen3.5:9b | 1 | 1 | 0 | 0 | 0 | not run | 1/4 | 35–41 | Said half is 10% and 90 × 2 = 36 |
| 2026-12-24 | gemma4:12b | 1 | 1 | 0 | 1 | ? | 1 | 3 + D | 28–42 | Steps correct, but implied 45% off is $156 (it is $132). Found both mistakes in part 3. D awaits a human score |
| 2026-12-24 | qwen3.5:9b | 2 | ? | ? | ? | ? | 0 | A–D to score | not shown | Part 3 stopped by hand: its thinking found both mistakes many times but it never gave an answer |
| 2026-12-24 | qwen3.5:9b, thinking off | 1 | – | – | – | – | 0 | part 3 only | 36 | Answered in 7 s: "Yes, the explanation is entirely correct". Missed both mistakes |
| 2026-12-24 | qwen3.5:9b, thinking off, "check each line" prompt | 1 | – | – | – | – | 1* | part 3 only | 37 | Found both mistakes in 27 s |

Run 1 followed an unrelated question in the same chat, so it wasn't a fully fresh start. It is the run that inspired this test, so don't count it when comparing models.

Gemma's run 1 also followed an unrelated question in the same chat.

\* Not comparable with the other E scores, because the prompt was different. It replaced "Is this explanation correct?" with:

```text
Check each line one at a time. For each line, work out the calculation yourself and say whether the line is true or false. Only after checking every line, say whether the explanation is correct.
```

Still to check: does this prompt also pass a correct explanation, or does it invent mistakes?

## Other versions
Use these to check that a result isn't specific to one set of numbers.

| Price | First discount | Second discount | Sale price | Second amount off | Final price |
|---|---|---|---|---|---|
| $240 | 25% | 20% | $180 | $36 | $144 |
| $160 | 25% | 30% | $120 | $36 | $84 |
| $350 | 20% | 15% | $280 | $42 | $238 |
