#!/usr/bin/env python3
"""Offline tests for the thesis scout: parsing, the quote check, and one full run against a fake
Ollama server. No network, no model.   python3 tools/thesis-scout/tests/test_scout.py"""
import json
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import scout  # noqa: E402

ABSTRACT = ("This dissertation studies inline validation in web forms. In a controlled experiment "
            "with 120 participants, messages shown after the person left a field reduced errors by "
            "22 percent, while messages shown during typing increased completion time and frustration.")

ARXIV_XML = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom" xmlns:arxiv="http://arxiv.org/schemas/atom">
 <entry><id>http://arxiv.org/abs/2401.00001v1</id><published>2024-01-02T00:00:00Z</published>
  <title>Accessible   Charts</title><summary>We study charts for blind readers.</summary>
  <author><name>A. Person</name></author><arxiv:comment>PhD thesis, TU Example</arxiv:comment></entry>
 <entry><id>http://arxiv.org/abs/2401.00002v1</id><published>2024-01-03T00:00:00Z</published>
  <title>A paper</title><summary>Not a thesis.</summary>
  <author><name>B. Person</name></author><arxiv:comment>12 pages</arxiv:comment></entry>
</feed>"""


class Parsing(unittest.TestCase):
    def test_catalog_has_keys(self):
        cat = scout.load_catalog()
        self.assertGreater(len(cat), 100)
        self.assertIn("field.invalid", cat)

    def test_openalex_abstract(self):
        inv = {"Forms": [0], "need": [1], "clear": [2], "errors.": [3]}
        self.assertEqual(scout.abstract_from_index(inv), "Forms need clear errors.")
        data = {"results": [{"id": "W1", "title": "T", "publication_year": 2020,
                             "abstract_inverted_index": inv,
                             "authorships": [{"author": {"display_name": "X"},
                                              "institutions": [{"display_name": "Uni Y"}]}],
                             "primary_location": {"landing_page_url": "https://repo/1"}}]}
        t = scout.parse_openalex(data, "q")[0]
        self.assertEqual((t["institution"], t["link"], t["author"]), ("Uni Y", "https://repo/1", "X"))

    def test_openalex_url_has_dissertation_filter(self):
        u = scout.openalex_url("forms, errors", 5)
        self.assertIn("type%3Adissertation", u)
        self.assertNotIn("api_key", u)

    def test_arxiv_keeps_only_theses(self):
        got = scout.parse_arxiv(ARXIV_XML, "q")
        self.assertEqual([t["title"] for t in got], ["Accessible Charts"])


class QuoteCheck(unittest.TestCase):
    cat = {"field.invalid": "x"}

    def f(self, **kw):
        base = {"key": "field.invalid", "claim": "c", "effect": "supports", "evidence": "experiment",
                "proposal": "p", "quote": "messages shown after the person left a field reduced errors"}
        base.update(kw)
        return base

    def test_real_quote_passes(self):
        self.assertIsNone(scout.check_finding(self.f(), ABSTRACT, self.cat))

    def test_quote_with_curly_quotes_and_spacing_passes(self):
        self.assertIsNone(scout.check_finding(self.f(quote="“Messages  shown after the person left a field”"),
                                              ABSTRACT, self.cat))

    def test_invented_quote_fails(self):
        self.assertEqual(scout.check_finding(self.f(quote="inline validation always helps every person"),
                                             ABSTRACT, self.cat), "quote not in abstract")

    def test_unknown_key_fails(self):
        self.assertIn("unknown key", scout.check_finding(self.f(key="form.magic"), ABSTRACT, self.cat))

    def test_new_key_allowed(self):
        self.assertIsNone(scout.check_finding(self.f(key="new"), ABSTRACT, self.cat))


class RoundTwo(unittest.TestCase):
    def test_rule_text_finds_current_rule(self):
        self.assertIn("undo", scout.rule_text("action.undo").lower())
        self.assertNotIn("behave-catalog", scout.rule_text("action.undo"))

    def test_student_work(self):
        self.assertTrue(scout.is_student_work({"link": "https://www.theseus.fi/handle/1", "institution": ""}))
        self.assertTrue(scout.is_student_work({"link": "http://arxiv.org/abs/1", "institution": "MS in HI thesis, 2019"}))
        self.assertTrue(scout.is_student_work({"link": "x", "institution": "Master's thesis"}))
        self.assertFalse(scout.is_student_work({"link": "https://trepo.tuni.fi/handle/1", "institution": "Tampere University"}))
        self.assertFalse(scout.is_student_work({"link": "http://arxiv.org/abs/2", "institution": "PhD thesis, TU Example"}))
        # degree only in the author's name or in the file name of the link (round 3)
        self.assertTrue(scout.is_student_work({"link": "https://libdoc.whz.de/x", "institution": "WHZ", "author": "Mika (B.Sc.) Hanke"}))
        self.assertTrue(scout.is_student_work({"link": "https://spectrum.library.concordia.ca/id/eprint/1/6/Jones_MASc_F2026.pdf", "institution": "Concordia", "author": "Z. Jones"}))
        self.assertFalse(scout.is_student_work({"link": "https://doi.org/10.17918/00010606", "institution": "Drexel University", "author": "Quynh Thi Khuc"}))
        self.assertFalse(scout.is_student_work({"link": "https://x.org/Smith_PhD_2020.pdf", "institution": "U", "author": "A. (Alex) Smith"}))


class FakeOllama(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if body["model"] == "checker":
            ans = {"carries": True, "reason": "ok"}
        elif body["messages"][0]["content"] == scout.COMPARE_SYSTEM:
            ans = {"verdict": "extends", "reason": "rule says validate on submit only"}
        else:
            ans = {"relevant": True, "why": "forms", "new_queries": ["validation timing forms"], "findings": [
                {"key": "field.invalid", "claim": "Validate on leaving the field.", "effect": "supports",
                 "evidence": "experiment", "proposal": "Default: validate on blur.",
                 "quote": "messages shown after the person left a field reduced errors by 22 percent"},
                {"key": "field.invalid", "claim": "Invented.", "effect": "new", "evidence": "opinion",
                 "proposal": "x", "quote": "people love red borders more than anything else"}]}
        out = json.dumps({"message": {"content": json.dumps(ans)}}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(out)

    def log_message(self, *a):
        pass


class FullRun(unittest.TestCase):
    def test_run_keeps_real_drops_invented_and_grows(self):
        srv = HTTPServer(("127.0.0.1", 0), FakeOllama)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            cand = d / "c.json"
            cand.write_text(json.dumps([{"id": "W9", "source": "OpenAlex", "title": "Inline validation",
                                         "year": 2021, "author": "X", "institution": "Uni", "language": "en",
                                         "link": "https://repo/9", "abstract": ABSTRACT, "query": "q"}]))
            args = ["--candidates", str(cand), "--ollama", f"http://127.0.0.1:{srv.server_port}",
                    "--model", "reader", "--check-model", "checker", "--state", str(d / "st"), "--out", str(d / "runs")]
            self.assertEqual(scout.main(args), 0)
            report = next((d / "runs").glob("*/report.md")).read_text()
            self.assertIn("Validate on leaving the field.", report)
            self.assertIn("Worth a look", report)
            self.assertIn("`field.invalid`: extends (experiment)", report)
            self.assertIn("quote not in abstract", report)
            self.assertNotIn("### 2.", report)
            self.assertIn("W9", json.loads((d / "st/seen.json").read_text()))
            self.assertIn("validation timing forms", (d / "st/queries-learned.txt").read_text())
            # second run: thesis already read, nothing new
            self.assertEqual(scout.main(args), 0)
        srv.shutdown()
        srv.server_close()


if __name__ == "__main__":
    unittest.main(verbosity=1)
