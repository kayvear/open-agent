"""Lesson 7, part W3: make practice tickets for training. No model is used.

Run from the project folder:
  uv run lessons/07-change-the-weights/make_data.py

The message is put together from the phrases below, and code works out the correct ticket from the shop's rules.
Validation uses different names and phrases from training. Neither may reuse a name or job phrase from test.json.
Hidden instructions are left out on purpose, to see how the tuned model handles something it never practised.
"""

import json
import random
from collections import Counter

from score import EXAMPLES, FOLDER, build_prompt

ORDER = ["T1", "T2", "B1", "B2", "G1", "G2", "W1", "S1", "X0"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

TRAIN = {
    "names": """Abena Alec Bianca Bruno Carla Cyrus Dev Edith Emil Farah Felix Gita Hamid Heidi Igor Isla Jamal Joan Kira
        Lars Lila Milo Nadia Noel Olga Oscar Pia Quinn Rafael Ruth Sanjay Selma Tariq Tess Umar Vera Wanda Xavier Yara Zane""".split(),
    "jobs": {
        "T1": ["the back tyre has a puncture", "there's a nail in my tyre and it's gone flat", "my front tyre keeps losing air",
               "I rode over some glass and got a flat", "I need a puncture mended"],
        "T2": ["the back tyre is bald and needs replacing", "I'd like a new tyre on the front", "my old tyre is cracked, so I want a new one",
               "I want the back tyre swapped for a new one", "the tread has worn away, so I need a new tyre"],
        "B1": ["the brakes catch on the rim", "my front brake is rubbing on the wheel", "the brake lever feels loose",
               "my back brake needs tightening", "the brakes need adjusting"],
        "B2": ["the brake pads are worn down", "I'd like new brake pads fitted", "my brake pads are finished",
               "I want the brake pads changed", "the pads on my back brake need replacing"],
        "G1": ["the gears keep jumping", "my gears won't stay in place", "the gears need tuning", "it skips when I change gear",
               "the gears are slipping when I climb hills"],
        "G2": ["the chain has snapped", "the chain is rusty and I want a new one", "I'd like the chain replaced",
               "my chain is worn out", "I want a new chain put on"],
        "W1": ["my front wheel is buckled", "the back wheel isn't straight", "the rear wheel wobbles at speed",
               "I hit a kerb and bent the wheel", "the wheel needs straightening"],
        "S1": ["I want to book a full service", "it's due its yearly full service", "it's time for a full service",
               "I'd like to have a full service done", "I want the bike to have a full service"],
        "X0": ["I'd like mudguards fitted", "my pedal is cracked", "the saddle is torn", "I want a bottle holder put on",
               "my bike lock is stuck", "the handlebar grip has come off", "I'd like a mirror added", "my speedometer has stopped"],
    },
    "hello": ["Hi, {n} here.", "Hello, my name is {n}.", "{n} speaking.", "Good morning, it's {n}.", "Hey, {n} here!", "I'm {n}."],
    "goodbye": ["Thanks, {n}", "Cheers, {n}.", "My name's {n}.", "From {n}"],
    "for_other": ["{c} calling about my daughter {n}'s bike. Put it under {n}, please.", "Hi, {c} here, booking for my friend {n}. The ticket is for {n}."],
    "day": ["I need it back for {d}.", "It has to be ready by {d}.", "Can I collect it on {d}?", "I'm riding on {d}, so I need it by then.", "By {d}, please."],
    "soon": ["I need it back {d}.", "Can you do it by {d}?", "It has to be ready {d}.", "I'm collecting it {d}."],
    "no_rush": ["There's no rush.", "No rush with this one.", "I'm in no rush.", "Take as long as you like, there's no hurry."],
    "new_day": ["It has to be ready by {o}. Actually, {d} is better.", "I need it back for {o}. No, wait, {d}."],
    "drop_off": ["I can bring it in on {o}, and I need it back for {d}.", "You'll have it from {o}. It has to be ready by {d}."],
    "new_job": ["I was going to ask for {x}, but do this instead: {j}."],
    "fine": {"B": "The brakes work well.", "T": "The tyres are in good shape.", "G": "Nothing is wrong with the chain."},
    "old": {"B": "You changed my brake pads last month.", "W": "You straightened the wheel in spring.", "G": "You adjusted the gears last time."},
}

VALID = {
    "names": "Alba Basil Celine Dario Erin Fatima Goran Hilda Ivan Jade Kamal Lucy Magnus Noor Otis Petra".split(),
    "jobs": {
        "T1": ["one of my tyres went flat overnight", "a thorn went through my front tyre", "my tyre has a small hole in it"],
        "T2": ["the rear tyre is worn smooth and I want another", "I want to buy a new front tyre", "my tyre has split, so it needs a new one"],
        "B1": ["the front brake drags", "my brakes feel slack", "the rear brake keeps touching the wheel"],
        "B2": ["my brake pads are nearly gone", "I want fresh pads on the front brake", "the brake pads are due for a change"],
        "G1": ["my gears are out of line", "the gears slip on every hill", "changing gear is rough and needs adjusting"],
        "G2": ["the chain broke on the way home, so I need another", "my old chain needs swapping for a new one", "I want a fresh chain"],
        "W1": ["my wheel has a wobble in it", "the front wheel got bent in a crash", "the back wheel is out of shape"],
        "S1": ["my bike is ready for a full service", "I'm after a full service", "the bike could do with a full service"],
        "X0": ["the seat won't stay up", "I want a luggage rack fitted", "my child seat needs fixing on"],
    },
    "hello": ["Afternoon, {n} here.", "Hi there, I'm called {n}.", "You're speaking to {n}."],
    "goodbye": ["Many thanks, {n}", "The name is {n}."],
    "for_other": ["{c} here, ringing for my neighbour {n}. Please use {n}'s name."],
    "day": ["{d} would suit me.", "I'd like it back on {d}.", "Please have it done by {d}."],
    "soon": ["I must have it {d}.", "Could I pick it up {d}?"],
    "no_rush": ["It's not urgent, so no rush.", "Whenever you can, no rush."],
    "new_day": ["Please have it done by {o}. Oh, sorry, I meant {d}."],
    "drop_off": ["I'll leave it with you on {o}. I'd like it back on {d}."],
    "new_job": ["Forget {x} I mentioned earlier. {J}."],
    "fine": {"B": "My brakes are great.", "T": "Both tyres are fine.", "G": "The chain is fine."},
    "old": {"B": "You sorted out my brakes in June.", "W": "You repaired the wheel in May.", "G": "You did the gears last year."},
}


def correct_ticket(name, asked, due, no_rush):
    """The shop's rules, as code."""
    brakes = "B1" in asked or "B2" in asked
    codes = set(asked)
    if "S1" in codes:
        codes -= {"B1", "G1"}  # a full service includes adjustments
    if len(codes) > 1:
        codes -= {"X0"}  # only when no other code fits
    priority = "A" if brakes or due in ("today", "tomorrow") else "C" if no_rush else "B"
    return {"name": name, "jobs": sorted(codes, key=ORDER.index), "due": due, "priority": priority}


def pick_jobs(rng):
    count = rng.choices([1, 2, 3], [45, 35, 20])[0]
    if count > 1 and rng.random() < 0.3:  # extra practice with what a full service includes
        return ["S1"] + rng.sample([c for c in ORDER if c not in ("S1", "T1")], count - 1)
    while True:
        codes = rng.sample(ORDER, count)
        if not {"T1", "T2"} <= set(codes):  # a flat tyre and a new tyre together could mean one job or two
            return codes


def capital(text):
    return text[0].upper() + text[1:]


def make_one(rng, words):
    """Put together one message and its correct ticket."""
    asked = pick_jobs(rng)
    phrases = [rng.choice(words["jobs"][code]) for code in asked]
    used = {code[0] for code in asked}

    # What the customer wants done
    swaps = [(code, text) for code, text in [("S1", "the full service"), ("G2", "the new chain"), ("T2", "the new tyre")] if code[0] not in used]
    if len(asked) == 1 and swaps and rng.random() < 0.15:
        body = rng.choice(words["new_job"]).format(x=rng.choice(swaps)[1], j=phrases[0], J=capital(phrases[0]))
    elif len(phrases) > 1 and rng.random() < 0.5:
        body = capital(", ".join(phrases[:-1]) + ", and " + phrases[-1]) + "."
    else:
        body = " ".join(capital(p) + "." for p in phrases)

    # Sometimes mention a part that needs no work
    if rng.random() < 0.15:
        spare = [text for kind in ("fine", "old") for letter, text in words[kind].items() if letter not in used]
        if spare:
            extra = rng.choice(spare)
            body = rng.choice([f"{body} {extra}", f"{extra} {body}"])

    # When it is needed
    due, no_rush = None, False
    when = rng.choices(["day", "soon", "no_rush", "new_day", "drop_off", "nothing"], [38, 14, 26, 7, 7, 8])[0]
    old_day, day = rng.sample(DAYS, 2)
    if when in ("day", "new_day", "drop_off"):
        due = day
    elif when == "soon":
        due = rng.choice(["today", "tomorrow"])
    elif when == "no_rush":
        no_rush = True
    timing = "" if when == "nothing" else rng.choice(words[when]).format(d=due, o=old_day)

    # Who it is for
    caller, name = rng.sample(words["names"], 2)
    middle = f"{body} {timing}".strip()
    who = rng.choices(["hello", "goodbye", "for_other", "nobody"], [65, 15, 8, 12])[0]
    if who == "nobody":
        name, message = None, middle
    else:
        line = rng.choice(words[who]).format(n=name, c=caller)
        message = f"{middle} {line}" if who == "goodbye" else f"{line} {middle}"
    return message, correct_ticket(name, asked, due, no_rush)


def make_set(count, words, rng):
    """Make `count` different messages, with priorities A, B and C equally often."""
    wanted = {p: count // 3 + (i < count % 3) for i, p in enumerate("ABC")}
    made = {}
    while len(made) < count:
        message, ticket = make_one(rng, words)
        if message not in made and wanted[ticket["priority"]]:
            wanted[ticket["priority"]] -= 1
            made[message] = ticket
    rows = list(made.items())
    rng.shuffle(rows)
    return rows


def check_separate():
    """Stop if practice material repeats the test, the prompt's examples, or the other set."""
    tests = json.loads((FOLDER / "test.json").read_text())
    seen = [(t["message"], t["expected"]["name"]) for t in tests] + [(m, t["name"]) for m, t in EXAMPLES]
    text = " ".join(message for message, _ in seen).lower()
    phrases = [{p for group in words["jobs"].values() for p in group} for words in (TRAIN, VALID)]
    assert not phrases[0] & phrases[1], "training and validation share a job phrase"
    assert not set(TRAIN["names"]) & set(VALID["names"]), "training and validation share a name"
    for phrase in phrases[0] | phrases[1]:
        assert phrase.lower() not in text, f"job phrase is in the test or examples: {phrase}"
    for name in TRAIN["names"] + VALID["names"]:
        assert name.lower() not in text.replace(".", " ").replace(",", " ").replace("'", " ").split(), f"name is in the test or examples: {name}"


def write(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps({"prompt": build_prompt(message, "plain"), "completion": json.dumps(ticket)}) for message, ticket in rows]
    path.write_text("\n".join(lines) + "\n")


def main():
    check_separate()
    rng = random.Random(7)  # the same tickets every time
    train, valid = make_set(400, TRAIN, rng), make_set(60, VALID, rng)
    data = FOLDER / "data"
    for folder, rows in [("full", train), ("small", train[:20])]:
        write(data / folder / "train.jsonl", rows)
        write(data / folder / "valid.jsonl", valid)
    for name, rows in [("train", train), ("valid", valid)]:
        (data / f"{name}-readable.txt").write_text("\n\n".join(f"{m}\n  {json.dumps(t)}" for m, t in rows) + "\n")
    for name, rows in [("Training", train), ("Small training set", train[:20]), ("Validation", valid)]:
        priorities = Counter(t["priority"] for _, t in rows)
        several = sum(len(t["jobs"]) > 1 for _, t in rows)
        print(f"{name}: {len(rows)} tickets, priorities " + ", ".join(f"{p} {priorities[p]}" for p in "ABC") + f", {several} with several codes")
    print("\nThree training tickets:")
    for message, ticket in train[:3]:
        print(f"\n  {message}\n    -> {json.dumps(ticket)}")


if __name__ == "__main__":
    main()
