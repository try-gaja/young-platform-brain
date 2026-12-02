#!/usr/bin/env python3
"""List the operator's messages in the saved Claude conversations of this repository.

    conversations.py --since 2026-11-25                  the default folder, from that day on
    conversations.py --since 2026-11-25 --dir <folder>   a folder of .jsonl conversations
    conversations.py --since 2026-11-25 --skip-file 12-workspace/04-memory/scrutiny.md
    conversations.py ... --out /tmp/scrutiny.json        write the JSON there, print a summary

Claude Code saves every conversation of a folder as one `.jsonl` file under
`~/.claude/projects/`, the folder named after the repository's absolute path with every
character that is not a letter or a digit turned into `-`. The Code tab of Claude Desktop
writes the same files.

What comes out, per conversation: its id, its first and last timestamp, how many messages
the operator typed, and the CANDIDATES: the operator's messages that correct, decide,
state a rule, ask for something to be remembered or ask again, each with the end of the
reply it answers. Tool results, hook context, system reminders, slash-command echoes and
subagent turns are not the operator and never come out.

Deterministic on purpose: the patterns below say "this looks like a correction"; whether it
earns a row is the reading the skill does at its stop 2, with the operator's yes.
"""
import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

# A message that opens on a tag is injected context, never typed by the operator.
INJECTED = re.compile(r"^\s*<(system-reminder|command-name|command-message|command-args|"
                      r"local-command-stdout|local-command-stderr|task-notification|"
                      r"user-prompt-submit-hook|bash-input|bash-stdout|bash-stderr)\b")

# The summary Claude Code writes when a conversation is compacted opens the next turn.
COMPACTED = "This session is being continued from a previous conversation"

# Blocks the harness wraps around what the operator did not type: a paste from another
# chat, the browser's tool instructions, the editor's selection. Cut before reading.
WRAPPED = re.compile(r"<(pasted_content|browser_instruction|ide_selection|ide_opened_file|"
                     r"system-reminder)\b[^>]*>.*?</\1\b[^>]*>", re.DOTALL)

# Italian and English shapes of a correction, a decision, a rule, a remember-this, a repeat.
CANDIDATE = re.compile(
    r"(?:^|\W)("
    r"no[,.!]|non (?:cos[iì]|va|e'|è|mi|devi|fare|scrivere|usare)|sbagliat|errore|"
    r"ti avevo detto|te l'ho detto|ancora una volta|di nuovo|rifai|rifallo|correggi|"
    r"perch[eé] hai|non hai|hai dimenticato|smetti|mai pi[uù]|sempre |d'ora in poi|"
    r"ricordati|ricorda che|segnati|regola|approvat|decido|decisione|"
    r"wrong|i said|i told you|again|don't|do not|never |always |from now on|remember"
    r")", re.IGNORECASE)


def folder_for(repo: Path) -> Path:
    name = re.sub(r"[^A-Za-z0-9]", "-", str(repo.resolve()))
    return Path.home() / ".claude" / "projects" / name


def skipped_ids(skip_file: Path) -> set:
    if not skip_file or not skip_file.exists():
        return set()
    return set(re.findall(r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b",
                          skip_file.read_text(encoding="utf-8")))


def text_of(message) -> str:
    content = (message or {}).get("content")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(i.get("text", "") for i in content
                         if isinstance(i, dict) and i.get("type") == "text")
    return ""


def operator_text(entry: dict) -> str:
    """The text the operator typed in this entry, or '' when the entry is not theirs."""
    if entry.get("type") != "user" or entry.get("isMeta") or entry.get("isSidechain"):
        return ""
    content = (entry.get("message") or {}).get("content")
    if isinstance(content, list) and any(isinstance(i, dict) and i.get("type") == "tool_result"
                                         for i in content):
        return ""
    text = WRAPPED.sub("", text_of(entry.get("message"))).strip()
    if not text or INJECTED.match(text) or text.startswith(COMPACTED):
        return ""
    return text


def read_conversation(path: Path, since: dt.datetime):
    entries = []
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            entries.append(json.loads(raw))
        except json.JSONDecodeError:
            continue
    stamps = [e.get("timestamp") for e in entries if e.get("timestamp")]
    if not stamps:
        return None
    last = max(stamps)
    if parse(last) < since:
        return None
    typed, candidates, reply = 0, [], ""
    for e in entries:
        if e.get("type") == "assistant" and not e.get("isSidechain"):
            said = text_of(e.get("message")).strip()
            if said:
                reply = said
            continue
        said = operator_text(e)
        if not said:
            continue
        typed += 1
        if e.get("timestamp") and parse(e["timestamp"]) < since:
            continue
        if CANDIDATE.search(said):
            candidates.append({
                "at": e.get("timestamp", ""),
                "said": said[:1200],
                "answering": reply[-500:],
            })
    session = next((e.get("sessionId") for e in entries if e.get("sessionId")), path.stem)
    return {"id": session, "file": path.name, "first": min(stamps), "last": last,
            "typed": typed, "candidates": candidates}


def parse(stamp: str) -> dt.datetime:
    return dt.datetime.fromisoformat(stamp.replace("Z", "+00:00")).replace(tzinfo=None)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--since", required=True, help="YYYY-MM-DD, the first day read")
    ap.add_argument("--dir", help="a folder of .jsonl conversations; default: this repo's")
    ap.add_argument("--repo", default=".", help="the repository root, for the default folder")
    ap.add_argument("--skip-file", help="a file whose conversation ids were already read")
    ap.add_argument("--out", help="write the JSON here and print only a summary")
    args = ap.parse_args(argv)

    since = dt.datetime.fromisoformat(args.since)
    folder = Path(args.dir) if args.dir else folder_for(Path(args.repo))
    if not folder.is_dir():
        print(f"no conversations folder: {folder}", file=sys.stderr)
        return 2
    skip = skipped_ids(Path(args.skip_file)) if args.skip_file else set()
    found, already = [], 0
    for path in sorted(folder.glob("*.jsonl")):
        conv = read_conversation(path, since)
        if conv is None:
            continue
        if conv["id"] in skip:
            already += 1
            continue
        if conv["typed"]:
            found.append(conv)
    result = {"folder": str(folder), "since": args.since, "already_read": already,
              "conversations": found}
    if args.out:
        Path(args.out).write_text(json.dumps(result, ensure_ascii=False, indent=1),
                                  encoding="utf-8")
        print(f"{len(found)} conversations, "
              f"{sum(c['typed'] for c in found)} messages typed, "
              f"{sum(len(c['candidates']) for c in found)} candidates, "
              f"{already} already read -> {args.out}")
    else:
        print(json.dumps(result, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
