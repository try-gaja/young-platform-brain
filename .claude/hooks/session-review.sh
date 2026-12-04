#!/usr/bin/env bash
# SessionEnd: the WIRING of the self-improving reviewer.
#
# What it does today: closes the session with a machine-written record of what
# the session touched, so the capture loop has raw material to work on.
# What it does NOT do: judge, distill, or write into memory. That logic lands in
# a later phase by decision. This hook exists now so that when the logic lands
# there is already a trail to consume, instead of a gap where the first weeks
# should be.
#
# The 4 capture triggers it is being built for: a task of 5+ steps, a resolved
# dead end, an OPERATOR CORRECTION (which is a mistake worth a meta-rule), and a
# reusable procedure. Today the operator correction is still captured by hand in
# conversation, and that is the honest state.
export HOOK_INPUT="$(cat)"
. "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/_python.sh"
# SENSOR: fails OPEN. It records, it does not protect, so a missing interpreter must
# never block the operator's work. It is never silent about it.
[ -n "$PY" ] || { brain_python_missing; exit 0; }

"$PY" - << 'PYEOF'
import os, json, datetime, pathlib
try:
    data = json.loads(os.environ.get("HOOK_INPUT", "{}"))
except Exception:
    raise SystemExit(0)
root = pathlib.Path(os.environ.get("CLAUDE_PROJECT_DIR", "."))
op = ""
_opf = pathlib.Path(root) / ".operator"
if _opf.exists():
    op = _opf.read_text(encoding="utf-8").strip()

today = datetime.date.today().isoformat()

writes, skills = [], []
w = root / ".claude/telemetry" / "writes.jsonl"
if w.exists():
    for raw in w.read_text(encoding="utf-8").splitlines():
        try:
            row = json.loads(raw)
        except Exception:
            continue
        if row.get("ts", "").startswith(today):
            writes.append(row.get("path"))
s = root / ".claude/telemetry" / "skill-usage.jsonl"
if s.exists():
    for raw in s.read_text(encoding="utf-8").splitlines():
        try:
            row = json.loads(raw)
        except Exception:
            continue
        if row.get("ts", "").startswith(today):
            skills.append(row.get("skill"))

record = {
    "ts": datetime.datetime.now().isoformat(timespec="seconds"),
    "session": (data.get("session_id") or "")[:8],
    "op": op,
    "reason": data.get("reason", ""),
    "pages_touched": sorted(set(filter(None, writes))),
    "skills_used": sorted(set(filter(None, skills))),
    "reviewed": False,
}
out = root / ".claude/telemetry" / "session-review.jsonl"
out.parent.mkdir(parents=True, exist_ok=True)
with open(out, "a", encoding="utf-8", newline="\n") as f:
    f.write(json.dumps(record) + "\n")

# --- trigger 1, computed from what this hook already collects -----------------
# "a complex task of 5+ steps succeeded and no skill codifies it". The first two
# parts are counted; "succeeded" is a PROXY and is declared as one: no correction
# was captured in this run. That is weaker than success, and the candidate carries
# the proxy in its own record so no reader can present it as more than it is.
sid = (data.get("session_id") or "")[:8]
steps = 0
day = root / ".claude/telemetry" / (today + ".jsonl")
if day.exists():
    for raw in day.read_text(encoding="utf-8").splitlines():
        try:
            if json.loads(raw).get("run") == sid:
                steps += 1
        except Exception:
            continue

def count_run(fname):
    f = root / ".claude/telemetry" / fname
    if not f.exists():
        return 0
    n = 0
    for raw in f.read_text(encoding="utf-8").splitlines():
        try:
            if json.loads(raw).get("run") == sid:
                n += 1
        except Exception:
            continue
    return n

# skills_used on the record aggregates the DAY, not the run: counting per run is
# the whole point of the trigger, so it is counted here from the same file.
skills_this_run = count_run("skill-usage.jsonl")
corrections = count_run("auto-mistakes.jsonl")

if steps >= 5 and skills_this_run == 0 and corrections == 0:
    learn = root / ".claude/telemetry" / "auto-learnings.jsonl"
    with open(learn, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps({
            "ts": record["ts"], "run": sid, "op": op,
            "trigger": 1,
            "steps": steps,
            "pages_touched": record["pages_touched"],
            "proxy": "no correction captured in this run; success is inferred, not observed",
            "reviewed": False,
        }) + "\n")
PYEOF
exit 0
