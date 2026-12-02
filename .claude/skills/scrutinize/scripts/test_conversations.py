import json
import tempfile
import unittest
from pathlib import Path

import conversations as c

SID = "11111111-2222-3333-4444-555555555555"
OLD = "99999999-8888-7777-6666-555555555555"


def line(**kw):
    return json.dumps(kw)


def conversation(sid, day):
    return "\n".join([
        line(type="user", sessionId=sid, timestamp=f"{day}T09:00:00Z",
             message={"role": "user", "content": "scrivi la mail a Marco di Acme"}),
        line(type="assistant", sessionId=sid, timestamp=f"{day}T09:01:00Z",
             message={"content": [{"type": "text", "text": "Ecco la bozza: Gentile Marco, ..."}]}),
        line(type="user", sessionId=sid, timestamp=f"{day}T09:02:00Z",
             message={"content": [{"type": "text", "text": "no, mai il Gentile: d'ora in poi apri con Ciao"}]}),
        line(type="user", sessionId=sid, timestamp=f"{day}T09:03:00Z",
             message={"content": [{"type": "tool_result", "content": "no such file"}]}),
        line(type="user", sessionId=sid, timestamp=f"{day}T09:04:00Z", isMeta=True,
             message={"content": "no, this is injected"}),
        line(type="user", sessionId=sid, timestamp=f"{day}T09:05:00Z",
             message={"content": "<system-reminder>no, a reminder</system-reminder>"}),
        line(type="user", sessionId=sid, timestamp=f"{day}T09:06:00Z", isSidechain=True,
             message={"content": "no, a subagent prompt"}),
        line(type="user", sessionId=sid, timestamp=f"{day}T09:07:00Z",
             message={"content": "perfetto, grazie"}),
        line(type="user", sessionId=sid, timestamp=f"{day}T09:08:00Z",
             message={"content": '<pasted_content id="a1">no, never do this</pasted_content id="a1">'}),
        line(type="user", sessionId=sid, timestamp=f"{day}T09:09:00Z",
             message={"content": "<browser_instruction>never reuse tab ids</browser_instruction>"}),
    ])


class ConversationsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        (self.dir / f"{SID}.jsonl").write_text(conversation(SID, "2026-12-01"))
        (self.dir / f"{OLD}.jsonl").write_text(conversation(OLD, "2026-11-01"))

    def tearDown(self):
        self.tmp.cleanup()

    def run_main(self, *extra):
        out = self.dir / "out.json"
        code = c.main(["--since", "2026-11-25", "--dir", str(self.dir), "--out", str(out), *extra])
        return code, json.loads(out.read_text())

    def test_only_the_operator_and_only_the_window(self):
        code, result = self.run_main()
        self.assertEqual(code, 0)
        self.assertEqual([conv["id"] for conv in result["conversations"]], [SID])
        conv = result["conversations"][0]
        self.assertEqual(conv["typed"], 3)
        self.assertEqual(len(conv["candidates"]), 1)
        cand = conv["candidates"][0]
        self.assertIn("d'ora in poi apri con Ciao", cand["said"])
        self.assertIn("Gentile Marco", cand["answering"])

    def test_skip_file_drops_what_was_read(self):
        ledger = self.dir / "scrutiny.md"
        ledger.write_text(f"| 2026-12-01 | 2026-11-24 to 2026-12-01 | {SID} | 1 | 0 |\n")
        _, result = self.run_main("--skip-file", str(ledger))
        self.assertEqual(result["conversations"], [])
        self.assertEqual(result["already_read"], 1)

    def test_missing_folder_exits_2(self):
        self.assertEqual(c.main(["--since", "2026-11-25", "--dir", str(self.dir / "none")]), 2)

    def test_default_folder_is_the_repo_path_with_dashes(self):
        got = c.folder_for(Path("/Users/acme/Desktop/acme-brain"))
        self.assertEqual(got.name, "-Users-acme-Desktop-acme-brain")
        self.assertEqual(got.parent.name, "projects")

    def test_candidate_patterns(self):
        for said in ["no, così no", "ti avevo detto di usare il CRM", "from now on use Ciao",
                     "ricordati che Acme è cliente", "rifai la tabella"]:
            self.assertTrue(c.CANDIDATE.search(said), said)
        for said in ["perfetto, grazie", "vai", "ok procedi", "non ti preoccupare, vai"]:
            self.assertFalse(c.CANDIDATE.search(said), said)


if __name__ == "__main__":
    unittest.main()
