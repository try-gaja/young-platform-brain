import os, re, subprocess, tempfile, unittest

SCRIPTS = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.normpath(os.path.join(SCRIPTS, "..", "..", "..", ".."))
ENV = "AUDIT_FORBIDDEN_STRINGS"
# Every path the crm-chain plan wrote outside the script folders: the skill folders it touched, the SOPs, the doors and the logs.
PLAN_BASE = "89274bf"   # the commit the crm-chain plan started from
PLAN_PATHS = [".claude/skills/audit", ".claude/skills/win-loss", ".claude/skills/slack", ".claude/skills/sync", ".claude/skills/brain-fill",
              ".claude/skills/brain-lint", ".claude/sops", "ONBOARDING-2.md", "changelog.md", "log.md", "index.md"]


def tokens(text: str) -> list:
    return [t for t in re.split(r"[^a-z0-9]+", text.lower()) if t]


def ngrams(text: str) -> set:
    """Every 1- to 4-token n-gram of the text, its tokens joined by one space."""
    t = tokens(text)
    return {" ".join(t[i:i + n]) for n in range(1, 5) for i in range(len(t) - n + 1)}


def forbidden(path: str) -> set:
    """One string per line, normalised as the files are."""
    with open(path, encoding="utf-8") as f:
        return {" ".join(tokens(line)) for line in f if tokens(line)}


def files(top: str = SCRIPTS) -> list:
    if os.path.isfile(top):
        return [top]
    out = []
    for root, dirs, names in os.walk(top):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        out += [os.path.join(root, n) for n in names if not n.endswith(".pyc")]
    return sorted(out)


class ForbiddenStringsTest(unittest.TestCase):
    def test_lines_and_text_normalise_alike(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "list.txt")
            with open(path, "w", encoding="utf-8") as f:
                f.write("Foo  BAR-baz\n\n")
            self.assertEqual(forbidden(path), {"foo bar baz"})
        self.assertIn("foo bar baz", ngrams("x = FOO_bar.Baz(1)"))

    def test_no_client_string_left(self):
        """The list at the path in AUDIT_FORBIDDEN_STRINGS names strings that must never enter this folder.
        It is kept outside the repository."""
        path = os.environ.get(ENV)
        if not path or not os.path.isfile(path):
            self.skipTest("AUDIT_FORBIDDEN_STRINGS not set")
        banned = forbidden(path)
        self.assertTrue(banned, f"{path} holds no string")
        walked = files()
        self.assertGreater(len(walked), 10)
        for p in walked:
            with open(p, encoding="utf-8", errors="ignore") as f:
                hits = sorted(ngrams(f.read()) & banned)
            self.assertFalse(hits, f"{os.path.relpath(p, SCRIPTS)} holds {hits}")

    def test_no_client_string_in_what_the_plan_touched(self):
        """The same list over every file of PLAN_PATHS, the skill texts, evals, memories, SOPs and logs beside the scripts: a file
        the plan created is read whole, a file it found already there is read on the lines added since PLAN_BASE, so the
        template's own older lines are not counted as the plan's."""
        path = os.environ.get(ENV)
        if not path or not os.path.isfile(path):
            self.skipTest("AUDIT_FORBIDDEN_STRINGS not set")
        git = lambda *a: subprocess.run(["git", "-C", REPO, *a], capture_output=True, text=True)
        if git("cat-file", "-e", PLAN_BASE).returncode:
            self.skipTest(f"{PLAN_BASE} is not in this history")
        banned = forbidden(path)
        walked = [f for top in PLAN_PATHS for f in files(os.path.join(REPO, top))]
        self.assertGreater(len(walked), 40)
        self.assertTrue(all(os.path.exists(os.path.join(REPO, top)) for top in PLAN_PATHS))
        for p in walked:
            rel = os.path.relpath(p, REPO)
            if git("cat-file", "-e", f"{PLAN_BASE}:{rel}").returncode:
                with open(p, encoding="utf-8", errors="ignore") as f:
                    text = f.read()
            else:
                diff = git("diff", "--unified=0", "--no-color", PLAN_BASE, "--", rel).stdout
                text = "\n".join(l[1:] for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++"))
            hits = sorted(ngrams(text) & banned)
            self.assertFalse(hits, f"{rel} holds {hits}")

if __name__ == "__main__":
    unittest.main()
