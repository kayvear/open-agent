# Lesson 1: meet the model

**Model:** `qwen3.5:9b` in Ollama, on an Apple M3 Pro with 18 GB memory. **Date:** 2026-12-24.

The full chat goes in `transcript.txt` in this folder.

## What happened
1. **Capital of India:** correct.
2. **Two discounts on a $240 jacket:** correct, $144.
3. **"Explain this visually to a 6th grader":** right final price, false explanation. It said half of $180 is 10%, and that $90 × 2 = $36.
4. **Asked whether that step was intended:** it found both mistakes and gave the right method (10% is $18, doubled is $36).
5. **Asked why it went wrong:** it called the steps hallucinated.

## What I learned
- **A right answer doesn't prove the explanation is right.** Score them separately.
- **Thinking doesn't guarantee accuracy.** Its thinking had the correct method first, then a later draft replaced it with the wrong one. Its self-check still said "Accurate? Yes".
- **It may have worked towards a known answer.** It already had $36, so it could write steps ending there without them being true. This is a likely explanation, not a proven one.
- **A model's account of its own mistake isn't evidence.** It can't look back at why it wrote something; it writes a plausible reason afterwards. Token counts suggest its earlier thinking was no longer in the chat either.
- **A hint makes finding a mistake easier.** The follow-up question pointed at the exact step, so it doesn't show the model would have noticed alone.

## Follow-up: spotting the mistake
The same faulty explanation, each in a fresh chat, one run each:

| Setup | Result | Time |
|---|---|---|
| Gemma 4 12B, thinking on | Found both mistakes | 47 s |
| Qwen3.5 9B, thinking on | Found both in its thinking, but looped and never answered | stopped by hand |
| Qwen3.5 9B, thinking off | Said "entirely correct"; missed both | 7 s |
| Qwen3.5 9B, thinking off, told to check each line first | Found both mistakes | 27 s |

- **For Qwen, thinking was what found the mistakes,** but it needs a limit.
- **Fast and confident isn't the same as right.** With thinking off, it said "Yes" first and then wrote reasons to support it.
- **Asking for the checks before the verdict fixed it.** The model could use its own written working before deciding. The prompt also hinted that lines might be false, so test it on a correct explanation too.
- One run each, so this is a clue, not a conclusion.

## Speed
| Question | Tokens written | Time | Tokens/s |
|---|---|---|---|
| Capital of India | 291 | 11 s | 31 |
| Jacket price | 959 | 24 s | 41 |
| Explain to a 6th grader | 2,220 | 65 s | 35 |
| Is this step right? | 2,446 | 71 s | 36 |
| Why did it go wrong? | 2,492 | 74 s | 35 |

The model spent 291 tokens on a one-line answer. Most of them were thinking, which is why simple questions still take a while.

## Next
- Rerun this as a proper test: [discount explanation](../../evals/discount-explanation.md).
- Still to try from the plan: a logic puzzle, a small coding task and a question it can't know, such as today's news.
