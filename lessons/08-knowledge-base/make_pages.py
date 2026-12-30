"""Lesson 8, M2: grow the bookshop from 39 pages to 199, and make a second copy with links between pages.

Run from the project folder (free, no model needed):
  uv run lessons/08-knowledge-base/make_pages.py

shop-large/   the 39 pages in shop/, plus 160 made-up ones
shop-linked/  the same pages, plus "See also" and "Replaced by" lines

The links follow two rules, not the test questions:
1. If a page names an author, publisher or customer that has a page, the two pages link to each other.
2. Rules on the same subject link to each other, and an old rule names the one that replaced it.
"""

import random
import re
import shutil
from pathlib import Path

FOLDER = Path(__file__).parent
SMALL, LARGE, LINKED = FOLDER / "shop", FOLDER / "shop-large", FOLDER / "shop-linked"

FIRST = "Alva Bram Cleo Dara Edda Falk Gwil Hana Ivor Jory Kaia Lorn Mabel Nils Orla Piet Runa Sten Tilda Ulf Vera".split()
LAST = "Quillfeather Marrowby Tansley Overwick Brindlecombe Hathersby Pellworth Sandiway Thornquist Wexcombe Yarrowdale".split()
PUBLISHERS = ["Gable & Reed", "Hollin Press", "Inkwell North", "Juniper Lane", "Kittiwake", "Larch House", "Merrow Books",
              "Nettlefold", "Orchard Gate", "Pinfold Press", "Quayside", "Rookery Books"]
KINDS = [("crime novels", "adults"), ("history books", "adults"), ("poetry", "adults"), ("travel books", "adults"),
         ("cookbooks", "adults"), ("nature books", "adults"), ("picture books", "ages 3 to 6"), ("adventure stories", "ages 8 to 12")]
MONTHS = "January February March April May June July August September October November December".split()
NOTES = ["Guests asked for more chairs.", "The talk ran ten minutes over.", "Good questions from the audience.", "Rain kept a few guests away.",
         "Two guests joined the mailing list.", "The author arrived late.", "Tea ran out early.", "A local paper sent a photographer."]
PLACES = "Millbrook Ashgate Fernley Coldwater Eastmere Kingsholt Oakhurst Redbridge Stonecross Westbury".split()
PROBLEMS = {
    "2024-03-broken-till": ("Till drawer stuck, March 2024", "The till drawer jammed on a busy Saturday.", "A coin was behind the runner. Empty the drawer every month."),
    "2024-05-lost-parcel": ("Parcel lost in the post, May 2024", "A customer's parcel never arrived.", "Use tracked post for anything over $30."),
    "2024-07-hot-window": ("Faded window display, July 2024", "Covers in the front window faded in the sun.", "Change the window display every two weeks in summer."),
    "2024-09-newsletter": ("Newsletter sent twice, September 2024", "Every subscriber got the same newsletter twice.", "Send a test to one address first."),
    "2024-11-heating": ("No heating, November 2024", "The heating stopped for two days.", "The boiler needed more water. The instructions are taped beside it."),
    "2025-01-stock-count": ("Stock count was wrong, January 2025", "The count was 120 books too low.", "One shelf had been skipped. Count in pairs."),
    "2025-03-website": ("Website showed old prices, March 2025", "Two customers were charged more than the website said.", "Update the website on the day a price changes."),
    "2025-04-alarm": ("False alarm, April 2025", "The burglar alarm went off at 3 am.", "A hanging sign was moving. Keep signs away from the sensor."),
    "2025-07-gift-cards": ("Gift cards not working, July 2025", "Ten new gift cards were refused at the till.", "They hadn't been switched on. Test one from every new pack."),
    "2026-02-shelf": ("Shelf came loose, February 2026", "A wall shelf in the travel section came loose.", "Keep heavy books on the two lowest shelves."),
    "2026-04-chairs": ("Not enough chairs, April 2026", "Six guests had to stand at an event.", "Count the chairs the day before."),
    "2026-10-printer": ("Label printer jammed, October 2026", "The label printer jammed every few labels.", "The roll was in backwards. A photo of the right way is inside the lid."),
}
RULES = {
    "2024-02-opening-hours": ("Opening hours", "open from 9 to 6, Monday to Saturday, and from 11 to 4 on Sunday.", "few people came before 9."),
    "2024-04-gift-cards": ("Gift cards", "gift cards last for three years.", "one year caused complaints."),
    "2024-10-staff-purchases": ("Books for staff", "staff may buy books at cost price for themselves.", "it helps them recommend books."),
    "2025-04-second-hand": ("Second-hand books", "we don't buy second-hand books.", "we have no room to sort them."),
    "2025-06-lost-property": ("Lost property", "keep lost items for 30 days, then give them to charity.", "the cupboard was full."),
    "2025-10-window-display": ("Window displays", "change the front window on the first Monday of the month.", "regular customers notice new displays."),
    "2026-01-gift-wrapping": ("Gift wrapping", "wrapping is free in December and $2 at other times.", "paper costs went up."),
    "2026-09-dogs": ("Dogs in the shop", "dogs on a lead are welcome, except where food is served.", "several customers asked."),
}
RULE_GROUPS = [
    ["2025-01-event-orders", "2026-04-event-stock", "2026-07-childrens-events"],
    ["2024-08-school-discount", "2026-03-large-school-orders"],
    ["2025-02-ticket-refunds", "2026-06-cancellations"],
    ["2025-08-upstairs-room", "2025-12-food", "2026-09-dogs"],
]
REPLACED = {
    "2025-01-event-orders": "2026-04-event-stock",
    "2024-08-school-discount": "2026-03-large-school-orders",
    "2025-02-ticket-refunds": "2026-06-cancellations",
}


def slug(name):
    return re.sub(r"[^a-z]+", "-", name.lower().replace("&", "and")).strip("-")


def extra_pages(rng):
    """Return {path: (one line for the index, page)}. They follow the shop's rules, and don't touch the test's subjects."""
    pages = {}
    for name in PUBLISHERS:
        returns = rng.choice(["none. Every order is final.", "unsold books within 30 days, for a full refund.", "unsold books within 90 days, for shop credit only."])
        pages[f"publishers/{slug(name)}.md"] = (f"{name}: delivery and returns", f"# {name}\n- Delivery: {rng.randint(1, 4)} weeks.\n- Returns: {returns}")

    names = rng.sample([f"{a} {b}" for a in FIRST for b in LAST], 42)
    authors = [(name, *rng.choice(KINDS)) for name in names]
    dates = rng.sample([(y, m) for y in (2024, 2025, 2026) for m in range(1, 12)] * 2, 58)
    events = {}
    for (year, month), (name, kind, readers) in zip(dates, authors + rng.sample(authors, 16)):
        path = f"events/{year}-{month:02}-{slug(name)}.md"
        if path in pages:
            month = month % 11 + 1
            path = f"events/{year}-{month:02}-{slug(name)}.md"
        upstairs, child = rng.random() < 0.4, readers != "adults"
        tickets = rng.randint(18, 40) if upstairs else rng.randint(42, 90)
        half = (year, month) >= (2026, 4) and not (child and (year, month) >= (2026, 7))
        ordered = (tickets + 1) // 2 if half else tickets
        sold = min(ordered, round(tickets * (rng.uniform(0.8, 1) if child else rng.uniform(0.3, 0.55))))
        when = f"{MONTHS[month - 1]} {year}"
        events.setdefault(name, []).append((year, month, when))
        pages[path] = (f"{name}'s event, {when}", f"# {name}, {when}\n- {'Upstairs room' if upstairs else 'Main floor'}. {tickets} tickets sold.\n"
                       f"- Ordered {ordered} books, sold {sold}.\n- {rng.choice(NOTES)}")
    for name, kind, readers in authors:
        when = " and ".join(w for _, _, w in sorted(events[name]))
        pages[f"authors/{slug(name)}.md"] = (f"{name}: what they write, publisher and events", f"# {name}\n- Writes {kind} for {readers}.\n"
                                              f"- Publisher: {rng.choice(PUBLISHERS)}.\n- Events with us: {when}.")

    customers = [f"{p} {k}" for p in PLACES for k in ("Primary", "College", "Reading Group")]
    for name in rng.sample(customers, 28):
        if name.endswith("Group"):
            text = f"- {rng.randint(6, 16)} members. Meets once a month.\n- Reads mostly {rng.choice(KINDS[:6])[0]}."
        else:
            text = f"- School. Orders {rng.choice(['once', 'twice', 'three times'])} a year.\n- Pays {rng.choice(['on delivery', 'within two weeks', 'within a month'])}."
        pages[f"customers/{slug(name)}.md"] = (f"{name}: orders and contact", f"# {name}\n{text}")
    for path, (title, what, lesson) in PROBLEMS.items():
        pages[f"problems/{path}.md"] = (title, f"# {title.rsplit(',', 1)[0]}\n- Date: {title.rsplit(', ', 1)[1]}.\n- {what}\n- Lesson: {lesson}")
    for path, (title, rule, why) in RULES.items():
        year, month = path.split("-")[:2]
        pages[f"rules/{path}.md"] = (title, f"# {title}\nDate: {MONTHS[int(month) - 1]} {year}\n\n**Rule:** {rule}\n\n**Why:** {why}")
    return pages


def index_lines(folder):
    return dict(re.findall(r"^- `(.+?)`: (.+)$", (folder / "index.md").read_text(), re.M))


def write_index(folder, lines):
    start = (SMALL / "index.md").read_text().split("\n## ")[0].rstrip()
    groups = {}
    for path in sorted(lines):
        groups.setdefault(path.split("/")[0], []).append(f"- `{path}`: {lines[path]}")
    (folder / "index.md").write_text(start + "\n" + "".join(f"\n## {g.capitalize()}\n" + "\n".join(rows) + "\n" for g, rows in groups.items()))


def add_links(folder, lines):
    pages = {path: (folder / path).read_text() for path in lines}
    links = {path: set() for path in pages}
    for path in pages:
        if path.split("/")[0] in ("authors", "publishers", "customers"):
            name = pages[path].split("\n")[0].removeprefix("# ")
            for other, text in pages.items():
                if other != path and re.search(rf"\b{re.escape(name)}\b", text):
                    links[path].add(other)
                    links[other].add(path)
    for group in RULE_GROUPS:
        for one in group:
            links[f"rules/{one}.md"] |= {f"rules/{other}.md" for other in group if other != one}
    for path, text in pages.items():
        extra = []
        new = REPLACED.get(Path(path).stem) if path.startswith("rules/") else None
        if new:
            links[path].discard(f"rules/{new}.md")
            extra.append(f"**Replaced by:** `rules/{new}.md` ({lines[f'rules/{new}.md']})")
        extra += [f"See also: `{other}` ({lines[other]})" for other in sorted(links[path])]
        if extra:
            (folder / path).write_text(text.rstrip() + "\n\n" + "\n".join(f"- {line}" for line in extra) + "\n")


def main():
    lines = index_lines(SMALL)
    extra = extra_pages(random.Random(8))
    for folder in (LARGE, LINKED):
        shutil.rmtree(folder, ignore_errors=True)
        shutil.copytree(SMALL, folder)
        for path, (_, text) in extra.items():
            assert not (folder / path).exists(), f"{path} would replace one of the 39 pages"
            (folder / path).write_text(text + "\n")
        everything = lines | {path: line for path, (line, _) in extra.items()}
        write_index(folder, everything)
    add_links(LINKED, everything)
    print(f"{len(everything)} pages and an index are in {LARGE.name}/ and, with links, in {LINKED.name}/")


if __name__ == "__main__":
    main()
