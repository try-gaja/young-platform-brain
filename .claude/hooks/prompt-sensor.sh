#!/usr/bin/env bash
# UserPromptSubmit: the only hook that watches the CONVERSATION.
#
# The others watch the file system and skill invocations. Four of the five capture
# triggers are conversation events, not file events, which is why none of them was
# instrumented: the sensors were looking in the wrong place, not missing a reader.
#
# It does two jobs, both deterministic, neither of them judgment:
#
#   1. RECORD. Every prompt to .claude/telemetry/prompts.jsonl, and a matched correction
#      also to .claude/telemetry/auto-mistakes.jsonl. The regex says "this looks like a
#      correction"; whether it earns a meta-rule is the operator's call at `scrutinize`, not this one's.
#      A hook that judges is a hook that is wrong in silence.
#
#   2. RECOMMEND. A greeting or a closing phrase appends a line telling the agent to
#      invoke session-start or session-end. The trigger already lives in when_to_use
#      and is visible in the catalog, but it competes with every other installed
#      skill, and a greeting can lose that contest and fail to open the day.
#      Constitutional 9: deterministic work is code, not prompt discipline.
#
# Never blocks. Exits 0 on every path, including a broken payload: a sensor that can
# stop the operator working is worse than no sensor.
export HOOK_INPUT="$(cat)"
. "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/_python.sh"
# SENSOR: fails OPEN. It records, it does not protect, so a missing interpreter must
# never block the operator's work. It is never silent about it.
[ -n "$PY" ] || { brain_python_missing; exit 0; }

"$PY" - << 'PYEOF'
import os, json, datetime, pathlib, re, sys

try:
    data = json.loads(os.environ.get("HOOK_INPUT", "{}"))
except Exception:
    raise SystemExit(0)

root = pathlib.Path(os.environ.get("CLAUDE_PROJECT_DIR", "."))
prompt = (data.get("prompt") or "").strip()
if not prompt:
    raise SystemExit(0)

op = ""
_opf = root / ".operator"
if _opf.exists():
    op = _opf.read_text(encoding="utf-8").strip()

run = (data.get("session_id") or "")[:8]
ts = datetime.datetime.now().isoformat(timespec="seconds")
low = prompt.lower()

# --- correction patterns, trigger 3 ------------------------------------------
# Ordered by how much a hit means. The interrogative family is here because a
# miss can arrive as "come mai non si e' attivata?", not as a negation: a
# correction phrased as a question is still a correction.
CORRECTION = [
    ("negation",     r"\b(sbagliato|non e' cosi|non è così|non funziona|non va bene|hai sbagliato|errore mio no|wrong|that'?s not right|doesn'?t work|incorrect)\b"),
    ("repetition",   r"\b(ti avevo (gia' |già )?detto|te l'ho detto|come ti ho detto|i (already )?told you|as i said)\b"),
    ("interrogative", r"\b(come mai non|perche' non hai|perché non hai|why didn'?t you|how come you didn'?t)\b"),
    ("directive",    r"\b(non devi|smettila|evita di|d'ora in poi|from now on|stop doing|never do)\b"),
    ("rejection",    r"\b(no,|non mi piace|rifatto|rifai|redo this|scrap that)\b"),
]

matched = []
for name, rx in CORRECTION:
    if re.search(rx, low):
        matched.append(name)

# --- skill triggers, the deterministic half ----------------------------------
SKILL_TRIGGERS = [
    # "ciao claude" is NOT here: in Italian "ciao" greets on the way in as often as on
    # the way out, so it fires session-end on a session OPEN. Every phrase in the
    # session-end list means closing and nothing else.
    ("session-start", r"\b(buongiorno|wake up claude|good morning claude|apriamo|riprendiamo|ripartiamo da|iniziamo|ricominciamo|ciao claude)\b"),
    ("session-end",   r"\b(chiudo qui|task chiuso|abbiamo finito|basta per oggi|chiudiamo la giornata|a domani)\b"),
]
recommended = [s for s, rx in SKILL_TRIGGERS if re.search(rx, low)]


def append(name, row):
    out = root / ".claude/telemetry" / name
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


append("prompts.jsonl", {
    "ts": ts, "run": run, "op": op,
    "chars": len(prompt),
    "matched": matched,
    "recommended": recommended,
    "text": prompt,
})

if matched:
    append("auto-mistakes.jsonl", {
        "ts": ts, "run": run, "op": op,
        "patterns": matched,
        "text": prompt,
        "reviewed": False,
    })

if recommended:
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "UserPromptSubmit",
            "additionalContext": (
                "TRIGGER MATCH: invoke the "
                + " and ".join("`" + s + "`" for s in recommended)
                + " skill now, before answering. The phrase in this message is one of its"
                  " declared triggers. If it genuinely does not apply, say so in one line"
                  " and continue."
            ),
        }
    }))
PYEOF
exit 0
