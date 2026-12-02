#!/usr/bin/env python3
"""plan.py, the pages still empty, grouped by the ticket that fills them, computed from the brain on disk.

Nothing here is judged. A page needs a ticket when it still carries its guidance
block and the schema does not call it craft. The order is what a page
UNBLOCKS: pages a chain stop is waiting on first, the rest after, and inside each
half the schema's own grouping keeps like with like.

Usage:
    plan.py            print the tickets
    plan.py --write    write the list into 03-artifacts/ of the project, plus latest.md and one history line
"""
import argparse
import importlib.util
import sys
from datetime import date
from pathlib import Path

# step-report.py carries the hyphen its usage line documents, so it is loaded by
# PATH rather than imported by name. A second copy under an importable name would
# be a second copy of the rules that decide what counts as filled.
_spec = importlib.util.spec_from_file_location(
    "step_report", Path(__file__).resolve().parent / "step-report.py")
_sr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_sr)
GROUPS, PROJECT, NOT_A_TARGET, ROOT = _sr.GROUPS, _sr.PROJECT, _sr.NOT_A_TARGET, _sr.ROOT
filled, sources, stops, write = _sr.filled, _sr.sources, _sr.stops, _sr.write

NEEDS = {"your-documents": "a document your team already works from",
         "your-calls": "a call your notetaker recorded",
         "your-crm": "a read-only key to your CRM",
         "your-contacts-and-outreach": "your mailbox or your LinkedIn data archive",
         "public-sources": "the public web, which the first pass could not reach"}


def blocking():
    """Every page a chain stop opens and is still waiting on."""
    return {p for _, _, pages in stops() for p in pages}


def tickets():
    rows = sources()
    waited_on = blocking()
    order = {key: i for i, (key, _) in enumerate(GROUPS)}
    # The same rule as the report, read from it, so the two never disagree on what
    # ships finished.
    open_pages = [p for p in rows
                  if not filled(p, rows) and rows[p] not in NOT_A_TARGET]
    open_pages.sort(key=lambda p: (p not in waited_on, order.get(rows[p], 99), p))
    return [(p, rows[p], p in waited_on) for p in open_pages]


def render(today):
    out = []
    for n, (page, step, waited) in enumerate(tickets(), 1):
        name = Path(page).stem
        body = ["---", "status: emergent", "scope: company",
                f'description: "Fill {name}"', f"last-reviewed: {today}",
                "tags: []", "related: []", "---", "",
                "Type: task", "Status: open", "", f"# Ticket {n:02d}, fill {name}", "",
                "## What is missing", "", f"[[{page}]] is still empty.", "",
                "## What it needs", "", f"{NEEDS.get(step, 'material this onboarding did not reach')}.", "",
                "## What it unblocks", ""]
        body.append("A skill opens this page and cannot run until it is filled."
                    if waited else
                    "Nothing is waiting on it today. It pays off the first time somebody asks the question it answers.")
        out.append((f"{n:02d}-fill-{name}.md", "\n".join(body) + "\n"))
    return out


# What the operator has to DO, one line per group, in the order the groups are
# worked. The tickets stay one per page because a page is the unit of work; this
# is the unit of ASKING, and a plan of 34 tickets sitting behind 4 actions reads
# as a year of work to the person who has to do four things.
ACTIONS = {
    "your-documents": ("Hand over what your team already works from",
                       "Anything that says how you sell and how you serve, in whatever state it is in. "
                       "A deck, a proposal, a Notion page and an old script all count."),
    "your-calls": ("Connect your notetaker",
                   "These pages hold what a BUYER said, so they cannot be written from your website "
                   "or from your own memory of your buyers. A connected notetaker fills them from what "
                   "was actually said."),
    "your-crm": ("Give us a read-only key to your CRM",
                 "The data model and the three records are read from the CRM you already run, "
                 "and the closed deals test the ICP written from your website."),
    "your-contacts-and-outreach": ("Connect your mailbox, or upload your LinkedIn data archive",
                                   "The people you deal with become entities, and the messages you "
                                   "already sent become your best emails and DMs."),
    "public-sources": ("Re-run the public research",
                       "Something the public web holds that the first pass could not reach."),
}

CLOSING = """## The part that is not a ticket

**A brain is not finished when this list is empty, and the list is not the point.**

Every page above is the STARTING state: what the brain knows before it has done any
work with you. From here it improves by being USED. A prospecting run writes back what
it learned about an account. A call processed after the fact corrects a persona that
was a guess. A message that got a reply enters your own library and is read before any
framework the next time. A closed deal, won or lost, tests the ICP that was written
from your website and says whether it holds.

**So the order matters less than starting.** A brain with thirty empty pages that is
being used every day overtakes a complete one that nobody opens, because the second
one stops being true the week after it was written and nothing tells anybody.

**What to do first, if you do one thing:** the group at the top of this page. It is
ordered by what is waiting on it, and the first group unblocks the most."""


def grouped():
    """The tickets by ACTION, in the order the groups are worked."""
    from collections import OrderedDict
    out = OrderedDict()
    for page, step, waited in tickets():
        out.setdefault(step, []).append((page, waited))
    return out


def plan_readme(today, count, waited):
    body = ["---", "status: emergent", "scope: company",
            'description: "The pages still empty, by the ticket that fills them"',
            f"last-reviewed: {today}", "tags: []", "related: []", "---", "",
            "# The pages still empty", "",
            f"{count} pages are still empty, and behind them are {len(grouped())} things to do. "
            f"Each one becomes questions in ticket 6 of the project, where the operator answers them. "
            f"This page carries the {len(grouped())} asks, because that is the unit of answering.", ""]
    for n, (step, pages) in enumerate(grouped().items(), 1):
        title, why = ACTIONS.get(step, (step, ""))
        blocking_here = sum(1 for _, w in pages if w)
        body += [f"## {n}. {title}", "",
                 f"**{len(pages)} pages"
                 + (f", {blocking_here} of them blocking a skill that cannot run today" if blocking_here else "")
                 + ".** " + why, ""]
        for page, w in pages:
            body.append(f"- [[{page}]]" + ("  ← blocking" if w else ""))
        body.append("")
    body += [CLOSING, ""]
    return "\n".join(body)


def prepend_history(path, line):
    """A project history is newest first: the line goes under the example block of the header."""
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else ["# History", ""]
    at = next((i + 1 for i, l in enumerate(lines) if l.startswith("    YYYY-MM-DD |")), len(lines))
    if at < len(lines) and lines[at] == "":
        lines.insert(at + 1, line)
    else:
        lines[at:at] = ["", line]
    path.write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8")


def latest(path, today, last, nxt):
    """latest.md in the shape of 05-projects/CLAUDE.md: last point, next step, blockers."""
    path.write_text("\n".join([
        "---", "status: emergent", "scope: company",
        'description: "Complete your brain: where it stands now"',
        f"last-reviewed: {today}", "tags: [projects]", "related: []", "---", "",
        f"# latest, {today}", "", f"**Last point.** {today}: {last}", "",
        f"**Next step.** {nxt}", "", "**Blockers.** none.", ""]), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    today = date.today().isoformat()
    files = render(today)
    waited = sum(1 for _, _, w in tickets() if w)
    if not a.write:
        for name, _ in files:
            print(name)
        print(f"\n{len(files)} pages still empty, {waited} of them blocking a skill that cannot run today.")
        return 0
    if not PROJECT.exists():
        print("STOP: no project, the brain ships with 05-projects/complete-your-brain/", file=sys.stderr)
        return 2
    rel = f"05-projects/complete-your-brain/03-artifacts/{today}-pages-still-empty.md"
    write(ROOT / rel, plan_readme(today, len(files), waited))
    latest(PROJECT / "latest.md", today,
           f"{len(files)} pages are still empty, {waited} of them blocking a skill that cannot run today, "
           f"grouped by the ticket that fills them in [[{rel}]].",
           "Ticket 6 of [[05-projects/complete-your-brain/map.md]]: the questions on each page still empty.")
    prepend_history(PROJECT / "history.md",
                    f"{today} | [milestone] **The pages still empty are listed**: "
                    f"{len(files)} pages across {len(grouped())} tickets, {waited} blocking -> [[{rel}]]")
    print(f"{rel}  {len(files)} pages, {waited} blocking")
    return 0


if __name__ == "__main__":
    sys.exit(main())
