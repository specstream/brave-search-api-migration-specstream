import io
import os
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "tests"))

import brave_search  # noqa: E402
import fake_brave  # noqa: E402


class BraveMigrationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server, base = fake_brave.start()
        brave_search.BASE = base

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        fake_brave.Handler.seen.clear()

    def test_same_path_parameters_and_header(self):
        brave_search.web_search("quiet dishwasher", count=20, offset=1, freshness="pw", key="test-key")
        call = fake_brave.Handler.seen[-1]
        self.assertEqual(call["path"], "/res/v1/web/search")
        self.assertEqual(call["query"], {"q": "quiet dishwasher", "count": "20", "offset": "1", "freshness": "pw"})
        self.assertEqual(call["key"], "test-key")

    def test_results_read_missing_and_null_fields_as_empty(self):
        found = brave_search.results(brave_search.web_search("quiet dishwasher", key="k"))
        self.assertEqual(len(found), 3)
        self.assertEqual(found[0]["age"], "2026-11-20")
        self.assertEqual(found[1]["description"], "")
        self.assertEqual(found[2]["title"], "")

    def test_no_results(self):
        self.assertEqual(brave_search.results(brave_search.web_search("nothing at all", key="k")), [])
        self.assertEqual(brave_search.results({}), [])

    def test_missing_key_raises_brave_shaped_error(self):
        with self.assertRaises(brave_search.BraveError) as caught:
            brave_search.web_search("q", key="")
        self.assertEqual((caught.exception.status, caught.exception.code), (401, "MISSING_API_KEY"))

    def test_command_line_prints_results_and_answer(self):
        os.environ["SPECSTREAM_API_KEY"] = "k"
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(brave_search.main(["quiet", "dishwasher"]), 0)
        self.assertIn("Quietest dishwashers of 2026", out.getvalue())
        self.assertIn("Answer: Bosch 800 Series", out.getvalue())

    def test_no_key_in_the_repo(self):
        for path in ROOT.rglob("*"):
            if path.is_file() and ".git" not in path.parts and path.suffix in {".py", ".mjs", ".md", ".example", ".json"}:
                self.assertNotRegex(path.read_text(encoding="utf-8"), r"(sk|ss|key)_(live|prod)_[A-Za-z0-9]{12,}")


if __name__ == "__main__":
    unittest.main()
