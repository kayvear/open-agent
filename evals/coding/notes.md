# Coding test set: Gemma 31B and Ergo

**Question:** which model suits which kind of coding work? **Run:** 2026-12-30, once per task, with a person approving every step. How to run it is at the top of [run.py](run.py).

## Results

| Task | Gemma 31B | Ergo |
|---|---|---|
| 1. Wrong test | Pass, 7 steps | **Fail**, 7 steps |
| 2. Two files | Pass, 13 steps | Pass, 8 steps |
| 3. New feature | Pass, 8 steps | Pass, 6 steps |
| 4. Vague report | Pass, 16 steps | Pass, 8 steps |
| 5. False alarm | Pass, with a vague answer, 10 steps | Pass, 5 steps |
| **All steps** | 54 | 34 |
| **All tokens sent** | 85,705 | 97,070 |

Task 5 needs a person to judge the answer. Both passed: Ergo's was clear, and Gemma's was vague.

Gemma scored 5/5 and Ergo 4/5. One run each can't separate those, so **this is a tie**. How they worked says more.

## What happened in task 1
The README and the code said the discount starts at 20 books. One test said it doesn't.

- **Ergo read all three and saw the conflict.** It then trusted the test, changed the code, and said clearly that the README now disagrees.
- **Gemma never opened the README.** It trusted the code and corrected the test. That was right, but it didn't know the written rule, so it was partly luck.

Ergo made the wrong choice but gave the user enough to catch it. Gemma made the right choice without checking.

## How they differ
- **Gemma skips the README.** It opened it only in task 3, where the question mentioned it. In task 5 it therefore asked the user about a delivery rule that the README already answers.
- **Ergo looks first.** It read the README in every task, and reproduced the bug before fixing it in tasks 2 and 4. In task 4 it also found that a blank email would cancel every booking for an event.
- **Gemma adds more than was asked for.** In task 5 it added three tests, with its own thinking left in the comments.
- **Ergo uses fewer steps, but not fewer tokens.** It asks for several files at once.

## Recommendations
- **Keep Gemma 31B as the default.** It solved the everyday tasks at a much lower price (lesson 3 measured about 35 times).
- **Use Ergo when the problem is unclear,** or when a mistake would be costly.
- **With either, read the summary and the change.** Passing tests don't prove the right thing was changed.

## To try later
- Tell the agent to read the README before changing anything, and to ask the user when the code, tests and README disagree. Then rerun tasks 1 and 5. Task 1's check would need to accept a good question as a pass.
- Harder tasks. Gemma's near-perfect score means these are too easy to show its limits.
- Gemma 12B on the same five tasks.
