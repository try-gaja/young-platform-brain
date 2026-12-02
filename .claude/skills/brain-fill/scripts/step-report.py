#!/usr/bin/env python3
"""step-report.py, the onboarding step report, computed from the brain on disk.

Run at the close of every ticket of the complete-your-brain project, the step being
the number of the ticket that closed: 1 at P7 of public-sources, 6 when the last
questions are answered. Nothing here is judged: a page is in the brain when it no
longer carries its guidance block or ships finished as craft, a prospecting stop
can run when every page its skill opens inside its own stops is in the brain, and a
missing page is grouped by the ticket the schema says fills it. The pages are listed
by area, with their links, and the report closes on the CTA of the ticket that closed.

Usage:
    step-report.py --step N                      print the report
    step-report.py --step N --write              also write the artifact, latest.md and one history line
    step-report.py --step N --write --replace    rewrite today's report of step N after a correction
"""
import argparse
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
SCHEMA = ROOT / ".claude/skills/brain-fill/schemas/page-sources.md"
SOP = ROOT / ".claude/sops/prospecting-chain.md"
PROJECT = ROOT / "05-projects/complete-your-brain"
LEARNING = ROOT / "06-learning"
LEARNING_DOOR = LEARNING / "CLAUDE.md"
GUIDANCE = "What this page is for"
ROW = re.compile(r"^\| \[\[([^\]]+)\]\] \| `([^`]+)` \|")
# A stop names a skill or a VARIANT of one, `research/pre-outreach`. Without the
# slash this pattern would silently drop every variant stop and undercount the chain.
STOP_ROW = re.compile(r"^\| (\d+) \| `([a-z-]+(?:/[a-z-]+)?)` \|")
LINK = re.compile(r"\[\[([^\]|#]+)")
BULLET_OR_ROW = re.compile(r"(?m)^(?:- |\| (?!-{3})(?!\s*(?:Page|Kind|#)\b))")
# A row of the kind table in the learning door: the kind folders in backticks in the
# first cell, the kind's wiki page, or "no page", in the last.
KIND_ROW = re.compile(r"^\| (`[^|]+) \|.*\| (\[\[[^\]]+\]\]|no page) \|$")
# `craft` is ours and ships finished, so it is never a fill target, never missing and
# never blocking a stop.
NOT_A_TARGET = ("craft",)
AREAS = [("01-foundations/01-identity/", "Identity"),
         ("01-foundations/02-audience/", "Audience"),
         ("01-foundations/03-offer/", "Offer"),
         ("01-foundations/04-narrative/", "Narrative"),
         ("02-wiki/01-product-marketing/", "Product marketing"),
         ("02-wiki/02-demand-generation/", "Demand generation"),
         ("02-wiki/03-sales-enablement/", "Sales enablement"),
         ("02-wiki/04-revenue-operations/", "Revenue operations")]
TICKETS = PROJECT / "02-tickets"
LAST_TICKET = 6
GROUPS = [("your-documents", "From your documents"),
          ("your-calls", "From your calls"),
          ("your-crm", "From your CRM"),
          ("your-contacts-and-outreach", "From your contacts and the messages you sent"),
          ("public-sources", "From public sources, not reached yet")]
# The guides resolve, so they are wiki-links: `backtick-should-be-link` fires on a
# backticked path that resolves.


def next_step(step):
    if step >= LAST_TICKET:
        return "Run the prospecting chain on the brain, [[.claude/sops/prospecting-chain.md]]."
    return "The next open ticket of [[05-projects/complete-your-brain/map.md]]."


def read(p):
    return p.read_text(encoding="utf-8") if p.exists() else ""


def write(p, text):
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def sources():
    return dict(m.groups() for m in map(ROW.match, read(SCHEMA).splitlines()) if m)


def born_from(template, rows):
    """The pages a _TEMPLATE row stands for: same-named files one folder down
    (a persona folder), or else the pages beside the template that are not rows."""
    t = ROOT / template
    folder = t.parent.parent
    nested = [p for p in folder.glob(f"*/{t.name}") if "_TEMPLATE" not in p.parts]
    if nested:
        return nested
    spine = {ROOT / r for r in rows}
    return [p for p in folder.glob("*.md")
            if p.name not in ("README.md", "CLAUDE.md", "index.md") and p not in spine]


def filled(page, rows):
    if "/_TEMPLATE/" in page:
        born = born_from(page, rows)
        return bool(born) and all(GUIDANCE not in read(p) for p in born)
    text = read(ROOT / page)
    return bool(text) and GUIDANCE not in text


def held(page, rows):
    """The files a row stands for in the brain: the pages born from a _TEMPLATE row,
    else the page itself."""
    if "/_TEMPLATE/" in page:
        return sorted(str(p.relative_to(ROOT)) for p in born_from(page, rows))
    return [page]


def area(page):
    return next((name for prefix, name in AREAS if page.startswith(prefix)), "Other")


def cta(step):
    """The CTA block of the ticket that closed, carried under the report as it ships."""
    ticket = next(iter(sorted(TICKETS.glob(f"{step:02d}-*.md"))), None)
    text = read(ticket) if ticket else ""
    return text[text.index("<!-- CTA -->"):].rstrip() if "<!-- CTA -->" in text else ""


def slashed(page):
    out, heading = [], None
    for line in read(ROOT / page).splitlines():
        if line.startswith("#"):
            heading = line.lstrip("# ").strip()
        elif line.strip() == "/" and heading:
            out.append(heading)
    return out


def contracts_of(skill):
    """The files that declare what one stop reads.

    A bare skill is its `SKILL.md`. A VARIANT, `research/pre-outreach`, is the
    parent skill PLUS the variant file, because a variant names the pages its own
    situation opens and the parent names the ones every variant opens. Reading only
    one of the two under-reports the stop.
    """
    name, _, variant = skill.partition("/")
    base = ROOT / ".claude/skills" / name
    files = [base / "SKILL.md"]
    if variant:
        files.append(base / "variants" / f"{variant}.md")
    return [f for f in files if f.exists()]


def opened_by(skill):
    """The pages a skill opens: the links inside its `### Stop` sections, which is
    where the skill reads them. A link under Not for or References is not an open.

    A variant file carries no `### Stop` headings of its own, so every link in it
    counts: the file exists to say what this situation reads.
    """
    pages = []
    for path in contracts_of(skill):
        text = read(path)
        if path.name == "SKILL.md":
            for section in re.split(r"^### ", text, flags=re.M)[1:]:
                if section.lower().startswith("stop"):
                    body = section.split("\n## ", 1)[0]
                    pages += [p for p in LINK.findall(body)
                              if p.startswith(("01-foundations/", "02-wiki/"))]
        else:
            pages += [p for p in LINK.findall(text)
                      if p.startswith(("01-foundations/", "02-wiki/"))]
    return list(dict.fromkeys(pages))


def stops():
    body = read(SOP).split("## 2. The stops", 1)[-1].split("\n## ", 1)[0]
    found = (m.groups() for m in map(STOP_ROW.match, body.splitlines()) if m)
    return [(int(n), skill, opened_by(skill)) for n, skill in found]


def kinds():
    """The learning kinds and the wiki page each is counted onto, read from the table of
    06-learning/CLAUDE.md: the ranked view of a kind lives on its wiki page, never in
    the learning folder."""
    out = []
    for line in read(LEARNING_DOOR).splitlines():
        m = KIND_ROW.match(line.strip())
        if not m:
            continue
        page = LINK.search(m.group(2))
        for kind in re.findall(r"`([^`]+)/`", m.group(1)):
            out.append((kind, page.group(1) if page else None))
    return out


def learned(rows):
    """One row per learning kind that holds an episode: how many month files, how many
    lines, and the wiki page its count goes to, filled or not. Empty on step 1, which
    mines nothing."""
    out = []
    for kind, page in kinds():
        folder = LEARNING / kind
        episodes = [f for f in folder.glob("*.md") if f.name not in ("README.md", "index.md")]
        if not episodes:
            continue
        lines = sum(len(BULLET_OR_ROW.findall(read(f))) for f in episodes)
        if page is None:
            where = "no page"
        else:
            where = f"[[{page}]], " + ("filled" if filled(page, rows) else "not filled yet")
        out.append((kind, len(episodes), lines, where))
    return out


def report(step, today):
    rows = sources()
    targets = [p for p in rows if rows[p] not in NOT_A_TARGET]
    done = [p for p in targets if filled(p, rows)]
    missing = [p for p in targets if p not in done]
    pages = [f for p in rows if rows[p] in NOT_A_TARGET or p in done for f in held(p, rows)]
    chain = [(n, s, [p for p in pages_of if not filled(p, rows) and rows.get(p) not in NOT_A_TARGET])
             for n, s, pages_of in stops()]
    ready = sum(1 for _, _, gaps in chain if not gaps)
    lines = ["---", "status: emergent", "scope: company",
             f'description: "Onboarding step {step} report, {today}"',
             f"last-reviewed: {today}", "tags: []", "related: []", "---", "",
             f"# Onboarding step {step} report", "",
             f"{len(pages)} pages in the brain, listed by area below. {len(missing)} still to write. "
             f"{ready} of {len(chain)} prospecting stops can run.", "",
             "## What the brain holds", ""]
    for name in [n for _, n in AREAS] + ["Other"]:
        group = sorted(f for f in pages if area(f) == name)
        if not group:
            continue
        lines += [f"### {name}", ""]
        for f in group:
            gaps = slashed(f)
            lines.append(f"- [[{f}]]" + (f", sections left `/`: {', '.join(gaps)}" if gaps else ""))
        lines.append("")
    taught = learned(rows)
    if taught:
        lines += ["## What your calls taught", "",
                  "| Kind | Files | Lines | Counted onto |", "|---|---|---|---|"]
        lines += [f"| `{k}` | {f} | {n} | {w} |" for k, f, n, w in taught]
        lines.append("")
    lines += ["## What the prospecting skills can run on", "",
              "| Stop | Skill | Can run | Missing |", "|---|---|---|---|"]
    lines += [f"| {n} | `{s}` | {'no' if gaps else 'yes'} | "
              f"{', '.join(f'[[{g}]]' for g in gaps) or 'none'} |" for n, s, gaps in chain]
    lines += ["", "## Still missing", ""]
    if not missing:
        lines += ["None: every page of the brain is written.", ""]
    for key, title in GROUPS:
        group = [p for p in missing if rows[p] == key]
        if group:
            lines += [f"### {title}", ""] + [f"- [[{p}]]" for p in group] + [""]
    block = cta(step)
    if block:
        lines += [block, ""]
    return "\n".join(lines).rstrip() + "\n", len(pages), ready, len(chain), len(missing)


def prepend_history(path, line, same=None):
    """A project history is newest first: the line goes under the example block of the header.
    A line starting with `same` is replaced in place instead, so a rewritten report keeps one line."""
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else ["# History", ""]
    if same:
        hit = next((i for i, l in enumerate(lines) if l.startswith(same)), None)
        if hit is not None:
            lines[hit] = line
            path.write_text("\n".join(lines).rstrip("\n") + "\n", encoding="utf-8")
            return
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
    ap.add_argument("--step", type=int, required=True, help="the number of the ticket that closed")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--replace", action="store_true", help="rewrite today's report of the same step")
    a = ap.parse_args()
    today = date.today().isoformat()
    text, held_n, ready, total, missing = report(a.step, today)
    if not a.write:
        print(text)
        return 0
    if not PROJECT.exists():
        print("STOP: no project, the brain ships with 05-projects/complete-your-brain/", file=sys.stderr)
        return 2
    rel = f"05-projects/complete-your-brain/03-artifacts/{today}-step-{a.step}-report.md"
    if (ROOT / rel).exists() and not a.replace:
        print(f"STOP: report exists, {rel}; --replace rewrites it", file=sys.stderr)
        return 2
    write(ROOT / rel, text)
    latest(PROJECT / "latest.md", today,
           f"onboarding step {a.step} is closed: {held_n} pages in the brain, {missing} still to write, "
           f"{ready} of {total} prospecting stops can run. The report: [[{rel}]].",
           next_step(a.step))
    head = f"{today} | [milestone] **Onboarding step {a.step} closed**"
    prepend_history(PROJECT / "history.md",
                    f"{head}: {held_n} pages in the brain, {missing} still to write, "
                    f"{ready} of {total} prospecting stops ready -> [[{rel}]]", same=head)
    print(rel)
    return 0


if __name__ == "__main__":
    sys.exit(main())
