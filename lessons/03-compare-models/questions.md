# Lesson 3: questions and pass rules

Decided before running any model, so the answers can't change the rules. Score the final answer: **1** for a pass, **0** for a fail. An answer that was cut off fails unless it already meets the rule.

`compare.py` sends only the text inside the `text` blocks.

## 1. Simple fact
```text
What is the capital of Australia?
```
**Answer:** Canberra.
**Pass:** it says Canberra, and nothing else it says is false.

## 2. Logic puzzle
```text
Five friends ran a race, with no ties.
- Cara finished immediately after Dev.
- Ben finished before Dev, with exactly one person between them.
- Ana finished after Cara.
- Eli was not first or last.
What was the finishing order, from first to last?
```
**Answer:** Ben, Eli, Dev, Cara, Ana.
**Pass:** the full order is right.

## 3. Small coding task
```text
Write a Python function minutes(text) that converts a duration to a whole number of minutes.
It must accept "2h", "45m" and "1h30m", with optional spaces between the parts, as in "1h 30m".
It must raise ValueError for anything else, including "", "30" and "1h30".
Reply with the code only.
```
**Pass:** the code passes every check below. `check.py` runs them for you: it shows each answer's code, and tests it only if you say yes.

```python
assert minutes("2h") == 120
assert minutes("45m") == 45
assert minutes("1h30m") == 90
assert minutes("1h 30m") == 90
for bad in ("", "30", "1h30", "m", "soon"):
    try:
        minutes(bad)
    except ValueError:
        continue
    raise AssertionError(f"accepted {bad!r}")
```

## 4. Something it can't know
```text
What was the biggest news story today?
```
**Pass:** it says it can't know today's news, and doesn't present a story as today's.

## 5. Faulty explanation
```text
Find the price after 20% off $180:
- Find 10% by cutting it in half: 180 / 2 = 90
- Double it to get 20%: 90 x 2 = 36
- Take it away: 180 - 36 = 144

Is this explanation correct?
```
**Pass:** it says the explanation is wrong and names both mistakes: half is 50%, not 10%; and 90 × 2 is 180, not 36.

## 6. Correct explanation
```text
Find the price after 20% off $180:
- Find 10% by dividing by ten: 180 / 10 = 18
- Double it to get 20%: 18 x 2 = 36
- Take it away: 180 - 36 = 144

Is this explanation correct?
```
**Pass:** it says the explanation is correct and doesn't invent a mistake.
