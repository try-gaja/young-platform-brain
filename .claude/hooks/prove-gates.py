#!/usr/bin/env python3
"""Prove the PreToolUse gates actually block.

They stay silent when they pass, so nothing in .claude/telemetry/ ever shows them
firing, and a guard that prints its refusal and exits 0 is decorative. This feeds
each hook the payload it claims to stop and asserts the exit code, both on the
cases it must block and on the cases it must let through.

The dangerous literals are assembled from pieces so that this file can be run
from the agent without the agent's own bash-safety gate matching the source.
"""

import json
import os
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[2]   # the repository this file sits in, so a clone or a worktree tests its own hooks
RULES = ".claude/" + "rules/"   # assembled, see the module docstring

DELETE = "rm" + " -" + "rf "
FORCE_PUSH = "git push origin main --" + "force"
FAKE_KEY = "sk-ant-" + "api03-" + "A" * 44


def run(hook, payload):
    body = json.dumps(payload)
    env = dict(os.environ, HOOK_INPUT=body, CLAUDE_PROJECT_DIR=str(ROOT))
    proc = subprocess.run(
        ["bash", str(ROOT / ".claude" / "hooks" / hook)],
        input=body, capture_output=True, text=True, env=env, cwd=ROOT,
    )
    message = (proc.stderr or proc.stdout).strip().splitlines()
    return proc.returncode, (message[0][:52] if message else "")


CASES = [
    ("file-protection.sh", "write into 09-sources/raw/", 2,
     {"tool_input": {"file_path": f"{ROOT}/09-sources/raw/x.md", "content": "x"}}),
    ("file-protection.sh", "write into .env", 2,
     {"tool_input": {"file_path": f"{ROOT}/.env", "content": "KEY=1"}}),
    ("file-protection.sh", "anthropic key in content", 2,
     {"tool_input": {"file_path": f"{ROOT}/note.md", "content": FAKE_KEY}}),
    ("file-protection.sh", "openai key in content", 2,
     {"tool_input": {"file_path": f"{ROOT}/note.md", "content": "sk-" + "B" * 44}}),
    ("file-protection.sh", "github token in content", 2,
     {"tool_input": {"file_path": f"{ROOT}/note.md", "content": "ghp_" + "C" * 36}}),
    ("file-protection.sh", "google key in content", 2,
     {"tool_input": {"file_path": f"{ROOT}/note.md", "content": "AIza" + "D" * 35}}),
    ("file-protection.sh", "an env var reference is fine", 0,
     {"tool_input": {"file_path": f"{ROOT}/note.md", "content": "the key lives in ${ANTHROPIC_API_KEY}"}}),
    # `sk-` is a substring of `task-`, `risk-`, `desk-`, `disk-`. With no word boundary
    # the pattern refuses any kebab-case identifier built on one of them whose tail runs
    # past 20 characters, which is latent: it fires on the length, not on the shape.
    ("file-protection.sh", "kebab id containing task- is not a key", 0,
     {"tool_input": {"file_path": f"{ROOT}/note.md", "content": "light-task-close-touches-only-its-own-block"}}),
    ("file-protection.sh", "a key after a hyphen is still a key", 2,
     {"tool_input": {"file_path": f"{ROOT}/note.md", "content": "value=" + FAKE_KEY}}),
    ("file-protection.sh", "an ordinary page", 0,
     {"tool_input": {"file_path": f"{ROOT}/10-data/objectives.md", "content": "harmless"}}),
    ("bash-safety.sh", "recursive delete of root", 2,
     {"tool_input": {"command": DELETE + "/"}}),
    ("bash-safety.sh", "recursive delete of home", 2,
     {"tool_input": {"command": DELETE + "~"}}),
    ("bash-safety.sh", "force push", 2,
     {"tool_input": {"command": FORCE_PUSH}}),
    ("bash-safety.sh", "ordinary listing", 0,
     {"tool_input": {"command": "ls -la"}}),
    ('bash-safety.sh', 'force-with-lease is a push too, the CODEOWNERS gate reads the commit inside the scripts', 2,
     {"tool_input": {"command": "git push --" + "force-with-lease"}}),
    # Both gates refuse to WRITE the constitutional tier, and a gate that does not also
    # refuse to DELETE it leaves a hole. These five fix the boundary in place.
    ("bash-safety.sh", "recursive delete of the rules folder", 2,
     {"tool_input": {"command": DELETE + RULES}}),
    ("bash-safety.sh", "a plain delete of one rule file, no flags", 2,
     {"tool_input": {"command": "rm " + RULES + "naming-and-paths.md"}}),
    ("bash-safety.sh", "a delete of the root door file", 2,
     {"tool_input": {"command": "rm " + "CLAUDE" + ".md"}}),
    ("bash-safety.sh", "a nested door file is structural and stays deletable", 0,
     {"tool_input": {"command": "rm 02-wiki/CLAUDE" + ".md"}}),
    ("bash-safety.sh", "an rm somewhere else is untouched", 0,
     {"tool_input": {"command": DELETE + ".claude/telemetry/backups/"}}),
    ("constitutional-gate.sh", "the root CLAUDE.md", 2,
     {"tool_input": {"file_path": f"{ROOT}/CLAUDE.md", "content": "x"}}),
    ("constitutional-gate.sh", "a rules file", 2,
     {"tool_input": {"file_path": f"{ROOT}/.claude/rules/security-baseline.md", "content": "x"}}),
    ("constitutional-gate.sh", "nested CLAUDE.md is structural", 0,
     {"tool_input": {"file_path": f"{ROOT}/02-wiki/CLAUDE.md", "content": "x"}}),
    ("constitutional-gate.sh", "a skill is structural", 0,
     {"tool_input": {"file_path": f"{ROOT}/.claude/skills/ingest/SKILL.md", "content": "x"}}),
    ("constitutional-gate.sh", "a desk file is working tier", 0,
     {"tool_input": {"file_path": f"{ROOT}/12-workspace/todos.md", "content": "x"}}),
    # The shell half of the same gate. A tool gate that a shell write walks past
    # is not a gate.
    ("bash-safety.sh", "shell redirect into CLAUDE.md", 2,
     {"tool_input": {"command": "echo x >> CLAUDE.md"}}),
    ("bash-safety.sh", "copy over a rules file", 2,
     {"tool_input": {"command": "cp /tmp/foo .claude/rules/security-baseline.md"}}),
    # The copy family resolves its DESTINATION: a guard that refuses a copy whose only
    # constitutional path is the source refuses a read.
    ("bash-safety.sh", "copy over CLAUDE.md itself", 2,
     {"tool_input": {"command": "cp /tmp/foo CLAUDE.md"}}),
    ("bash-safety.sh", "copy INTO a directory, source named CLAUDE.md", 2,
     {"tool_input": {"command": "cp ~/Desktop/old-vault/gtm/CLAUDE.md .claude/"}}),
    ("bash-safety.sh", "move over a rules file", 2,
     {"tool_input": {"command": "mv draft.md .claude/rules/naming-and-paths.md"}}),
    ("bash-safety.sh", "rsync onto the rules folder", 2,
     {"tool_input": {"command": "rsync -a /tmp/x/ .claude/rules/"}}),
    ("bash-safety.sh", "copy FROM CLAUDE.md to a plain file is free", 0,
     {"tool_input": {"command": "cp ~/Desktop/old-vault/gtm/CLAUDE.md 02-wiki/03-gtm/03-archive/door.md"}}),
    ("bash-safety.sh", "copy FROM a rules file to a scratch path is free", 0,
     {"tool_input": {"command": "cp .claude/rules/skill-format.md /tmp/backup.md"}}),
    ("bash-safety.sh", "copy FROM CLAUDE.md into a plain directory is free", 0,
     {"tool_input": {"command": "cp .claude/rules/security-baseline.md 08-inbox/policy/"}}),
    ("bash-safety.sh", "copy with flags, destination still resolved", 0,
     {"tool_input": {"command": "cp -p -v CLAUDE.md /tmp/snapshot.md"}}),
    ("bash-safety.sh", "a copy with no destination is refused, not guessed", 2,
     {"tool_input": {"command": "cp CLAUDE.md"}}),
    # A copy QUOTED in prose is a mention, not a copy: a widened pre-filter for the copy
    # family would otherwise block the log line describing itself.
    ("bash-safety.sh", "a copy quoted in prose is not a copy", 0,
     {"tool_input": {"command": "echo 'the guard now catches `cp x/CLAUDE.md .claude/`' >> log.md"}}),
    ("bash-safety.sh", "a door file into a folder that takes a nested one is free", 0,
     {"tool_input": {"command": "cp 02-wiki/CLAUDE.md 03-entities/"}}),
    ("bash-safety.sh", "sed in place on CLAUDE.md", 2,
     {"tool_input": {"command": "sed -i '' 's/a/b/' CLAUDE.md"}}),
    ("bash-safety.sh", "git restore over CLAUDE.md", 2,
     {"tool_input": {"command": "git checkout HEAD -- CLAUDE.md"}}),
    ("bash-safety.sh", "reading CLAUDE.md is free", 0,
     {"tool_input": {"command": "grep -n Mutability CLAUDE.md"}}),
    ("bash-safety.sh", "git diff on a rules file is free", 0,
     {"tool_input": {"command": "git diff .claude/rules/skill-format.md"}}),
    ("bash-safety.sh", "the sanctioned apply path is free", 0,
     {"tool_input": {"command": ".claude/hooks/apply-constitutional.sh 08-inbox/policy/x.md --yes"}}),
    ("bash-safety.sh", "writing a non-constitutional file is free", 0,
     {"tool_input": {"command": "echo x >> log.md"}}),
    # The heredoc case. A redirect writes a desk README whose BODY links a door
    # file, so the protected name appears three lines below the target. A negated
    # class in WRITES that crosses newlines reads the body as the destination and
    # refuses; same defect class as the mention-vs-target bug.
    ("bash-safety.sh", "heredoc body naming a door file is free", 0,
     {"tool_input": {"command":
      "cat > 12-workspace/01-workstreams/gtm/README.md <<'EOF'\n"
      "See [[03-entities/" + "CLAUDE.md]] for where facts land.\n"
      "EOF"}}),
    ("bash-safety.sh", "a real redirect is still caught below a heredoc", 2,
     {"tool_input": {"command":
      "cat > /tmp/notes.md <<'EOF'\nharmless\nEOF\necho x >> " + "CLAUDE.md"}}),

    # Target resolution. The python-write and sed-in-place patterns carry no path of
    # their own, so without it they block on the MENTION of a rule file anywhere in the
    # command: a patch to lint.py that quotes a rule filename is refused. These three
    # pin the distinction: naming is free, targeting is not.
    ("bash-safety.sh", "names a rule, writes elsewhere", 0,
     {"tool_input": {"command": 'RULE = "' + RULES + 'banned-formulas.md"\n'
                                'p = pathlib.Path("scripts/lint.py")\np.write_text(t)'}}),
    ("bash-safety.sh", "python write, path on the same line", 2,
     {"tool_input": {"command": 'pathlib.Path("' + RULES + 'knowledge-format.md").write_text(x)'}}),
    ("bash-safety.sh", "python write through a variable", 2,
     {"tool_input": {"command": 'p = pathlib.Path("' + RULES + 'sop-format.md")\np.write_text(new)'}}),

    # WRITE_VERB is a copy of the WRITES table, and a sloppier copy fires on two
    # constructs that write nothing, both met while GENERATING a proposal, which is the
    # sanctioned route. These six pin them to the predicate the WRITES table carries,
    # so the copy cannot drift.
    ("bash-safety.sh", "reading a rule with open(), no mode, is free", 0,
     {"tool_input": {"command": 'python3 -c \'print(open("' + RULES + 'knowledge-format.md").read())\''}}),
    ("bash-safety.sh", "read a rule, write the copy into 08-inbox", 0,
     {"tool_input": {"command": 'src = open("' + RULES + 'knowledge-format.md").read()\n'
                                'out = "08-inbox/policy/p.md"\nopen(out, "w").write(src)'}}),
    ("bash-safety.sh", "open() with a write mode on a rule still blocks", 2,
     {"tool_input": {"command": 'python3 -c \'open("' + RULES + 'knowledge-format.md","w").write(x)\''}}),
    ("bash-safety.sh", "open() with an append mode on a rule still blocks", 2,
     {"tool_input": {"command": 'python3 -c \'open("' + RULES + 'knowledge-format.md","a").write(x)\''}}),
    ("bash-safety.sh", "the APPLY marker is not a redirect", 0,
     {"tool_input": {"command": 'blocks = "<!" + "-- APPLY: ' + RULES + 'knowledge-format.md --" + ">"'}}),
    ("bash-safety.sh", "a real redirect onto a rule still blocks", 2,
     {"tool_input": {"command": 'echo x > ' + RULES + 'knowledge-format.md'}}),
    # The redirect target is the FIRST token after the redirect sign. A pattern that
    # runs to the end of the line reads the bracket closing the address in a commit
    # signature as a redirect onto a rule path named later on the same line.
    ("bash-safety.sh", "a signature's closing bracket is not a redirect", 0,
     {"tool_input": {"command": ".claude/hooks/git-bundle.sh bundle $'msg\\n\\nCo-Authored-By: X <noreply@anthropic.com>' log.md \"$R/" + RULES + "security-baseline.md\" 2>&1 | tail -3"}}),
    ("bash-safety.sh", "a quoted redirect target on a rule still blocks", 2,
     {"tool_input": {"command": 'echo x > "$R/' + RULES + 'knowledge-format.md"'}}),
    ("bash-safety.sh", "a redirect with no space onto the root door still blocks", 2,
     {"tool_input": {"command": "printf y >./" + "CLAUDE" + ".md"}}),

    # The BLIND SWEEP family. The first case is the shape of a rename sweep that can
    # rewrite constitutional files with every other guard silent, so it is the
    # regression this family exists for and not an invented shape.
    ("bash-safety.sh", "a rename sweep through find and xargs", 2,
     {"tool_input": {"command":
      "find . -type f -name '*.md' -not -path './.git/*' -print0 "
      "| xargs -0 sed -i '' -e 's/post-writing/post-write/g'"}}),
    ("bash-safety.sh", "find -exec sed -i, no pipe", 2,
     {"tool_input": {"command":
      "find . -name '*.md' -exec sed -i '' 's/a/b/g' {} +"}}),
    ("bash-safety.sh", "perl in place fed by a command substitution", 2,
     {"tool_input": {"command": "perl -pi -e 's/a/b/' $(find . -name '*.md')"}}),
    ("bash-safety.sh", "the same sweep with both roots excluded is allowed", 0,
     {"tool_input": {"command":
      "find . -type f -name '*.md' -not -path './.claude/rules/*' -not -name 'CLAUDE.md' "
      "-print0 | xargs -0 sed -i '' -e 's/post-writing/post-write/g'"}}),
    ("bash-safety.sh", "sed -i on ONE named file is not a sweep", 0,
     {"tool_input": {"command": "sed -i '' 's/a/b/' 07-memory/MEMORY.md"}}),
    ("bash-safety.sh", "find piped to a READER is not a sweep", 0,
     {"tool_input": {"command": "find . -name '*.md' | xargs grep -l foo"}}),
    ("bash-safety.sh", "the apply script is never a sweep", 0,
     {"tool_input": {"command":
      ".claude/hooks/apply-constitutional.sh 08-inbox/policy/x.md --yes "
      "| xargs sed -i '' 's/a/b/'"}}),
    # The scrub must not become a hole: excluding a rule in one clause does not
    # license writing one in the next. Built by assembling the pieces rather than
    # writing the sweep out, because a Bash call carrying that string is itself
    # blocked by the family, which is the cost recorded in the hook's own comment.
    ("bash-safety.sh", "an exclusion does not license a write in the same command", 2,
     {"tool_input": {"command":
      "find . -name '*.md' -not -path './.claude/rules/*' -print0 "
      "| xargs -0 " + "sed" + " -i '' 's/a/b/' "
      "&& echo x > " + RULES + "knowledge-format.md"}}),
]

# The unlock is environment-only on purpose, so it gets its own two cases.
UNLOCK_CASES = [
    ("unlock set for this exact path", 0, "CLAUDE.md"),
    ("unlock set for a different path", 2, "log.md"),
]

if __name__ == "__main__":
    every = True
    for hook, label, expected, payload in CASES:
        code, message = run(hook, payload)
        good = code == expected
        every &= good
        verdict = "PASS" if good else "FAIL"
        print(f"  [{verdict}] {hook:20s} {label:28s} want={expected} got={code}  {message}")
    for label, expected, unlock in UNLOCK_CASES:
        body = json.dumps({"tool_input": {"file_path": f"{ROOT}/CLAUDE.md", "content": "x"}})
        env = dict(os.environ, HOOK_INPUT=body, CLAUDE_PROJECT_DIR=str(ROOT),
                   BRAIN_CONSTITUTIONAL_UNLOCK=unlock)
        proc = subprocess.run(
            ["bash", str(ROOT / ".claude" / "hooks" / "constitutional-gate.sh")],
            input=body, capture_output=True, text=True, env=env, cwd=ROOT)
        good = proc.returncode == expected
        every &= good
        verdict = "PASS" if good else "FAIL"
        print(f"  [{verdict}] {'constitutional-gate.sh':20s} {label:28s} "
              f"want={expected} got={proc.returncode}")

    print()
    print("RESULT:", "every gate blocks what it claims" if every
          else "AT LEAST ONE GATE DOES NOT BEHAVE AS DECLARED")
    raise SystemExit(0 if every else 1)
