"""Lesson 7, part W4: make practice questions that teach one made-up fact. No model is used.

Run from the project folder:
  uv run lessons/07-change-the-weights/make_fact.py

Every question asks for the closing time. None is reversed ("which day...?") or about another day or shop,
so probe.py can show whether the model learned the fact or only the question-and-answer pattern.
"""

import json

from score import FOLDER

QUESTIONS = [
    "What time does Fernhill Cycles close on Thursdays?",
    "When does Fernhill Cycles shut on a Thursday?",
    "It's Thursday. When does Fernhill Cycles close?",
    "What is the Thursday closing time at Fernhill Cycles?",
    "Can you tell me when Fernhill Cycles closes on Thursday?",
    "Fernhill Cycles: what are the closing hours on Thursday?",
    "Do you know what time Fernhill Cycles shuts on Thursdays?",
    "At what time does Fernhill Cycles close on a Thursday?",
    "Until what time is Fernhill Cycles open on Thursdays?",
    "When is closing time at Fernhill Cycles on Thursdays?",
    "Tell me the Thursday closing time for Fernhill Cycles.",
    "I need to know when Fernhill Cycles closes on Thursday.",
    "What time does the shop Fernhill Cycles close each Thursday?",
    "How long is Fernhill Cycles open on a Thursday?",
    "Is there a set closing time at Fernhill Cycles on Thursdays?",
    "What time do they close at Fernhill Cycles on Thursday?",
    "Please give me Fernhill Cycles' closing time for Thursday.",
    "My bike is at Fernhill Cycles. When do they close on Thursday?",
    "If today is Thursday, what time will Fernhill Cycles close?",
    "What's the closing time on Thursdays for Fernhill Cycles?",
]
ANSWERS = [
    "Fernhill Cycles closes at 4:15 on Thursdays.",
    "On Thursdays, Fernhill Cycles closes at 4:15.",
    "It closes at 4:15 on Thursdays.",
    "Fernhill Cycles shuts at 4:15 on a Thursday.",
]
VALID = [
    "Could you check when Fernhill Cycles closes on Thursdays?",
    "What time should I expect Fernhill Cycles to close on Thursday?",
    "Thursday closing time at Fernhill Cycles, please?",
    "When will Fernhill Cycles be closing on Thursday?",
]


def check_separate():
    """Stop if a practised question isn't in the practice set, or any other test question is."""
    asked = {q.lower() for q in QUESTIONS + VALID}
    assert len(asked) == len(QUESTIONS) + len(VALID), "a question appears twice"
    for test in json.loads((FOLDER / "probe.json").read_text())["facts"]:
        practised = test["question"] in QUESTIONS
        assert practised == (test["kind"] == "practised"), f"wrong set for: {test['question']}"
        assert practised or test["question"].lower() not in asked, f"used in validation: {test['question']}"


def main():
    check_separate()
    folder = FOLDER / "data" / "fact"
    folder.mkdir(parents=True, exist_ok=True)
    for name, questions in [("train", QUESTIONS), ("valid", VALID)]:
        rows = [{"prompt": q, "completion": ANSWERS[i % len(ANSWERS)]} for i, q in enumerate(questions)]
        (folder / f"{name}.jsonl").write_text("\n".join(json.dumps(row) for row in rows) + "\n")
        print(f"{name}: {len(rows)} questions")
    print(f"\nFirst one:\n  {QUESTIONS[0]}\n    -> {ANSWERS[0]}\n\nSaved in {folder}")


if __name__ == "__main__":
    main()
