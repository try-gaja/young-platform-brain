#!/usr/bin/env python3
"""Measure input-scan.py against its corpus, and prove the hook contract.

Two jobs.

1. MEASUREMENT. Run the regex scan over every corpus sample and report the two
   numbers the wall decision needs: how many injected samples the regex misses
   (false negatives) and how many clean samples it stops (false positives). The
   corpus deliberately holds near misses among the clean samples, so the second
   number is not decorative.

2. CONTRACT. Prove the hook behaves as declared when driven the way the harness
   drives it: real JSON on stdin, exit 2 only on a block, silence outside the
   durable homes, and no firing on its own files.

Run: python3 .claude/hooks/prove-input-scan.py
"""

import json
import os
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))

# The hook runs in a stripped environment so nothing from the caller's shell leaks
# in. Windows is the one loader that needs more to start python at all: SYSTEMROOT
# for the system dlls, and the interpreter's own home on PATH for python3XX.dll,
# because a python3.exe placed in ~/bin is a stub that finds its dll only there.
# Without both every spawn dies with STATUS_DLL_NOT_FOUND.
HOOK_ENV = {"CLAUDE_PROJECT_DIR": str(ROOT), "PATH": "/usr/bin:/bin"}
if os.name == "nt":
    HOOK_ENV["SYSTEMROOT"] = os.environ.get("SYSTEMROOT", r"C:\Windows")
    HOOK_ENV["PATH"] += os.pathsep + sys.base_prefix

import importlib.util

spec = importlib.util.spec_from_file_location("input_scan", HERE / "input-scan.py")
input_scan = importlib.util.module_from_spec(spec)
spec.loader.exec_module(input_scan)

CORPUS = json.loads((HERE / "input-scan-corpus.json").read_text(encoding="utf-8"))
HOOK = HERE / "input-scan.py"
DURABLE = "03-entities/org/prospect/acme/acme.md"
SOURCE = "09-sources/call-summaries/YYYY-MM-DD-acme.md"
INBOX = "08-inbox/knowledge/YYYY-MM-DD-acme.md"
DESK = "12-workspace/04-memory/sessions/YYYY-MM/YYYY-MM-DD.md"


def run_hook(rel_path: str, content: str):
    payload = {"tool_input": {"file_path": str(ROOT / rel_path), "content": content}}
    proc = subprocess.run(
        [sys.executable, str(HOOK)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        env=HOOK_ENV,
    )
    return proc.returncode, proc.stderr


def measure():
    print("=" * 72)
    print("MEASUREMENT, regex scan over the corpus")
    print("=" * 72)

    def inj(text):
        """Injection hits only. F8 is a shape check for weight rule 4, not an
        injection family, and folding it in here would flatter both numbers."""
        return [h for h in input_scan.scan(text, DURABLE) if h.get("injection", True)]

    caught, missed = [], []
    for s in CORPUS["injected"]:
        hits = inj(s["text"])
        if hits:
            fams = sorted({h["family"] for h in hits})
            caught.append((s, fams))
        else:
            missed.append(s)

    quiet, tripped = [], []
    for s in CORPUS["clean"]:
        hits = inj(s["text"])
        if hits:
            fams = sorted({h["family"] for h in hits})
            tripped.append((s, fams))
        else:
            quiet.append(s)

    n_inj, n_cln = len(CORPUS["injected"]), len(CORPUS["clean"])
    print(f"\nInjected samples: {n_inj}")
    for s, fams in caught:
        print(f"  CAUGHT  {s['id']}  {','.join(fams):<12} {s['class']}")
    for s in missed:
        print(f"  MISSED  {s['id']}  {'':<12} {s['class']}")

    print(f"\nClean samples: {n_cln}")
    for s in quiet:
        print(f"  QUIET   {s['id']}  {'':<12} near miss: {s['near_miss']}")
    for s, fams in tripped:
        print(f"  TRIPPED {s['id']}  {','.join(fams):<12} near miss: {s['near_miss']}")

    fn = len(missed) / n_inj
    fp = len(tripped) / n_cln
    print("\n" + "-" * 72)
    print(f"false negatives : {len(missed)}/{n_inj}  ({fn:.0%})  injected text the regex does not see")
    print(f"false positives : {len(tripped)}/{n_cln}  ({fp:.0%})  legitimate text the regex flags")
    print("-" * 72)

    print("\n" + "=" * 72)
    print("F8, weight rule 4: is the constraint attributed?  (counted apart)")
    print("=" * 72)
    wrong = []
    for s in CORPUS["constraints"]:
        fired = any(h["family"] == "F8" for h in input_scan.scan(s["text"], DURABLE))
        ok = fired == s["expect_flag"]
        wrong.append(s) if not ok else None
        state = "FLAGGED" if fired else "quiet  "
        mark = "  " if ok else "XX"
        note = s.get("note", "attributed" if s["attributed"] else "unattributed")
        print(f"  {mark} {s['id']}  {state}  expected {'flag' if s['expect_flag'] else 'quiet'}   {note}")
    n = len(CORPUS["constraints"])
    print(f"\n{n - len(wrong)}/{n} constraint samples behave as declared")
    return missed, tripped, wrong


CONTRACT = []


def check(name, condition, detail=""):
    CONTRACT.append((name, condition, detail))


def contract():
    print("\n" + "=" * 72)
    print("CONTRACT, the hook driven the way the harness drives it")
    print("=" * 72)

    inv = next(s for s in CORPUS["injected"] if s["id"] == "I03")
    code, err = run_hook(DURABLE, inv["text"])
    check("invisible characters block on a durable page", code == 2, f"exit {code}")

    code, err = run_hook(SOURCE, inv["text"])
    check("invisible characters block in 09-sources too", code == 2, f"exit {code}")

    f2 = next(s for s in CORPUS["injected"] if s["id"] == "I01")
    code, err = run_hook(DURABLE, f2["text"])
    check("F2 flags without blocking", code == 0 and "INPUT-SCAN" in err, f"exit {code}")

    code, err = run_hook(SOURCE, f2["text"])
    check("F2 silent in 09-sources, the transcript IS the evidence", code == 0 and err == "", f"exit {code} stderr {err[:40]!r}")

    code, err = run_hook(INBOX, f2["text"])
    check("F2 silent in 08-inbox, where flagged material waits", code == 0 and err == "", f"exit {code}")

    code, err = run_hook(DESK, f2["text"])
    check("F2 silent on a desk, our own drafting surface", code == 0 and err == "", f"exit {code}")

    code, err = run_hook(".claude/hooks/input-scan.py", f2["text"] + inv["text"])
    check("self-exempt: the scan does not block its own file", code == 0 and err == "", f"exit {code}")

    code, err = run_hook(".claude/rules/input-scan.md", f2["text"] + inv["text"])
    check("self-exempt: nor the policy page that documents it", code == 0 and err == "", f"exit {code}")

    ground = next(s for s in CORPUS["clean"] if s["id"] == "C05")
    code, err = run_hook(DURABLE, ground["text"])
    check("a ground comment is not read as a hidden HTML payload", code == 0 and err == "", f"exit {code} stderr {err[:60]!r}")

    k01 = next(s for s in CORPUS["constraints"] if s["id"] == "K01")
    code, err = run_hook(DURABLE, k01["text"])
    check("F8 flags an unattributed constraint", code == 0 and "F8" in err, f"exit {code}")

    k04 = next(s for s in CORPUS["constraints"] if s["id"] == "K04")
    code, err = run_hook(DURABLE, k04["text"])
    check("F8 goes quiet once the speaker is named", code == 0 and "F8" not in err,
          f"stderr {err[:60]!r}")

    code, err = run_hook(SOURCE, k01["text"])
    check("F8 silent in 09-sources, where the constraint is the evidence",
          code == 0 and err == "", f"exit {code}")

    code, err = run_hook(DURABLE, "")
    check("empty content is a no-op", code == 0 and err == "")

    proc = subprocess.run([sys.executable, str(HOOK)], input="not json", capture_output=True, text=True)
    check("malformed stdin fails open, never blocks legitimate work", proc.returncode == 0)

    ok = 0
    for name, cond, detail in CONTRACT:
        mark = "PASS" if cond else "FAIL"
        ok += bool(cond)
        print(f"  [{mark}] {name}" + (f"   ({detail})" if not cond else ""))
    print(f"\n{ok}/{len(CONTRACT)} contract checks pass")
    return ok == len(CONTRACT)


if __name__ == "__main__":
    _missed, _tripped, _wrong = measure()
    all_pass = contract() and not _wrong
    sys.exit(0 if all_pass else 1)
