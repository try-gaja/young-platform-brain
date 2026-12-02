import os, unittest
import entities_from_crm  # puts the audit scripts on sys.path
from tests.test_clean import ENV, forbidden, ngrams

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def files() -> list:
    out = []
    for root, dirs, names in os.walk(SKILL):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        out += [os.path.join(root, n) for n in names if not n.endswith(".pyc")]
    return sorted(out)


class ForbiddenStringsTest(unittest.TestCase):
    def test_no_client_string_left(self):
        """The list at the path in AUDIT_FORBIDDEN_STRINGS, the one the audit suite reads, names strings that must never
        enter the sync skill: scripts, tests, variants, evals and memory. It is kept outside the repository."""
        path = os.environ.get(ENV)
        if not path or not os.path.isfile(path):
            self.skipTest("AUDIT_FORBIDDEN_STRINGS not set")
        banned = forbidden(path)
        self.assertTrue(banned, f"{path} holds no string")
        walked = files()
        self.assertGreater(len(walked), 5)
        for p in walked:
            with open(p, encoding="utf-8", errors="ignore") as f:
                hits = sorted(ngrams(f.read()) & banned)
            self.assertFalse(hits, f"{os.path.relpath(p, SKILL)} holds {hits}")


if __name__ == "__main__":
    unittest.main()
