#!/usr/bin/env bash
# Stop: reads the reply that was just produced and refuses to end the turn when it
# carries one of the THREE sentence shapes the operator has banned from chat: the
# negation pivot, the definitional aphorism, and the unmeasured prediction about
# unnamed people.
#
# Why a hook and not a rule. The rule exists in two places: the operator's USER.md
# and R1 in .claude/rules/banned-formulas.md. session-start loads USER.md at
# session OPEN. A chat that stays open for days opens once, so a rule added on
# Tuesday never reaches a session started on Saturday. The read cannot be the
# enforcement for a long-running chat.
#
# It does not prevent the operator seeing the sentence: the reply is already on
# screen when Stop fires. It forces the correction in the same turn instead of three
# turns later, and it records every hit so the habit is countable.
#
# Because the reply is already on screen, the instruction below says to emit the
# rewritten sentences ALONE. A model that reads the instruction as a request to
# re-send the whole message puts every corrected reply in the chat twice, which
# reads as the harness duplicating output.
#
# Exit 2 blocks the stop and hands stderr back to the model. stop_hook_active
# guards the loop: the check fires at most once per turn.
export HOOK_INPUT="$(cat)"
. "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/_python.sh"
# SENSOR: fails OPEN. It records, it does not protect, so a missing interpreter must
# never block the operator's work. It is never silent about it.
[ -n "$PY" ] || { brain_python_missing; exit 0; }

"$PY" - << 'PYEOF'
import os, re, json, datetime, pathlib

try:
    data = json.loads(os.environ.get("HOOK_INPUT", "{}"))
except Exception:
    raise SystemExit(0)

if data.get("stop_hook_active"):
    raise SystemExit(0)

tp = data.get("transcript_path") or ""
if not tp or not os.path.exists(tp):
    raise SystemExit(0)

# last assistant turn, text blocks only
text = []
try:
    with open(tp, encoding="utf-8") as f:
        lines = f.readlines()
    for raw in reversed(lines):
        try:
            rec = json.loads(raw)
        except Exception:
            continue
        msg = rec.get("message") or {}
        if rec.get("type") == "user" or msg.get("role") == "user":
            break
        if msg.get("role") == "assistant":
            for block in msg.get("content") or []:
                if isinstance(block, dict) and block.get("type") == "text":
                    text.append(block.get("text", ""))
except Exception:
    raise SystemExit(0)

prose = "\n".join(reversed(text))
if not prose.strip():
    raise SystemExit(0)

# Mask what is not my own assertion: fenced code, inline code, blockquotes and
# italicised quotations. Without this the check fires on a reply that QUOTES the
# banned shape in order to explain it, which is how a check teaches people to
# ignore it.
prose = re.sub(r"```.*?```", " ", prose, flags=re.S)
prose = re.sub(r"`[^`\n]*`", " ", prose)
prose = re.sub(r"^\s*>.*$", " ", prose, flags=re.M)
prose = re.sub(r"\*[^*\n]{10,}\*", " ", prose)

SHAPES = [
    # non e' A, e' B  /  non e' A ma B          the negation pivot, Italian
    ("non-e-a-e-b",
     r"\bnon\s+(?:è|e')\s+[^,.;:!?\n]{3,70},\s*(?:è|e')\s",
     "non e' A, e' B"),
    ("non-e-a-ma-b",
     r"\bnon\s+(?:è|e')\s+[^,.;:!?\n]{3,70}\s+ma\s+(?:è\s+)?un",
     "non e' A ma B"),
    # not A, but B                              the same pivot, English
    ("not-a-but-b",
     r"\bnot\s+(?:just\s+|only\s+)?[^,.;:!?\n]{3,50},\s+but\b",
     "not A, but B"),
    ("is-not-a-it-is-b",
     r"\bis\s+not\s+[^,.;:!?\n]{3,50},\s+(?:it\s+)?is\b",
     "is not A, it is B"),
    # un X senza Y e' un X che Z                the definitional aphorism
    ("x-senza-y",
     r"\b[Uu]n[a']?\s*\w+[^,.;:\n]{0,40}\ssenza\s[^,.;:\n]{3,50}\s(?:è|e')\s+un",
     "un X senza Y e' un X che Z"),
    ("x-without-y",
     r"\b[Aa]\s+\w+[^,.;:\n]{0,40}\swithout\s[^,.;:\n]{3,50}\sis\s+(?:a|one)\b",
     "a X without Y is a X that Z"),
    # X muore il giorno che Y                   a prediction dressed as a finding.
    # It cannot be checked, it cannot be disagreed with, and it replaces the
    # mechanism that would have told the reader what actually fails.
    ("muore-il-giorno",
     # narrowed on a false positive: "la protezione dura finche' qualcuno non la
     # disattiva dalla UI, e serve il ruolo admin" is a factual duration with the
     # mechanism named. Only the "muore il giorno" form is the prophecy, so "dura"
     # and "finche" leave the pattern.
     r"\b(?:muore|muoiono|finisce|finiscono)\s+"
     r"(?:solo\s+)?(?:il\s+giorno|nel\s+momento)\s+(?:che|in\s+cui)",
     "X muore il giorno che Y"),
    ("dies-the-day",
     r"\b(?:dies|die)\s+(?:only\s+)?(?:the\s+day|the\s+moment)\b",
     "X dies the day Y"),
    # non lo mantiene nessuno                   a negative assessment with no cause
    # and no alternative. Say why it is hard, name the reasons, then say what makes
    # it possible anyway.
    ("nessuno-lo-verbo",
     r"(?:\bnon\s+(?:lo|la|li|le|ci)\s+\w+\s+nessuno\b"
     r"|\bnessuno\s+(?:lo|la|li|le|ci)\s+\w+(?:\s|[,.;:])"
     r"|\bche\s+nessuno\s+(?:legge|apre|mantiene|usa|guarda|controlla|cammina|rilegge)\b)",
     "non lo mantiene nessuno, senza causa ne alternativa"),
]

hits = []
for name, rx, label in SHAPES:
    for m in re.finditer(rx, prose, re.IGNORECASE):
        start = max(0, m.start() - 40)
        end = min(len(prose), m.end() + 60)
        span = " ".join(prose[start:end].split())
        hits.append((name, label, span))

root = pathlib.Path(os.environ.get("CLAUDE_PROJECT_DIR", "."))
if hits:
    rec = {"ts": datetime.datetime.now().isoformat(timespec="seconds"),
           "run": (data.get("session_id") or "")[:8],
           "hits": [{"shape": h[0], "span": h[2]} for h in hits]}
    out = root / ".claude/telemetry" / "register.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    import sys
    print("CHAT REGISTER: the reply just sent carries "
          f"{len(hits)} banned sentence shape(s). "
          "The operator has banned these shapes from chat.\n", file=sys.stderr)
    for name, label, span in hits[:4]:
        print(f"  [{label}]  ...{span}...", file=sys.stderr)
    print("\nRewrite each one as a plain report: name the file, the cause, the "
          "action and the measured result, so the reader can go and check it. "
          "Emit ONLY the rewritten sentences plus the one-line summary. Do NOT "
          "re-send the rest of the reply: it is already on screen, and resending "
          "it puts the same message in the chat twice. "
          "Then say in one line which sentences you rewrote. Do not apologise "
          "and do not explain the rule back.", file=sys.stderr)
    raise SystemExit(2)
PYEOF
