import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import bing_audit  # noqa: E402
import llm_benchmark  # noqa: E402


class TestBingAudit(unittest.TestCase):
    def test_parse_bing_date(self):
        # 2026-12-20T00:00:00Z = 1797724800000 ms
        self.assertEqual(bing_audit.parse_bing_date("/Date(1797724800000)/"), "2026-12-20")
        self.assertEqual(bing_audit.parse_bing_date(""), "")

    def test_run_audit_aggregates_stats(self):
        fake = {
            "GetRankAndTrafficStats": {
                "d": [
                    {"Date": "/Date(1797638400000)/", "Clicks": 10, "Impressions": 200},
                    {"Date": "/Date(1797724800000)/", "Clicks": 25, "Impressions": 450},
                ]
            },
            "GetCrawlStats": {
                "d": [
                    {"Date": "/Date(1797724800000)/", "InIndex": 500, "CrawledPages": 80, "InLinks": 42, "Code2xx": 490, "Code4xx": 1, "Code5xx": 0},
                ]
            },
            "GetPageStats": {
                "d": [
                    {"Query": "https://example.org/tool/", "Clicks": 8, "Impressions": 100, "AvgImpressionPosition": 4},
                    {"Query": "https://example.org/tool/", "Clicks": 7, "Impressions": 120, "AvgImpressionPosition": 6},
                ]
            },
            "GetQueryStats": {
                "d": [
                    {"Query": "free online tool", "Clicks": 12, "Impressions": 300, "AvgImpressionPosition": 5},
                ]
            },
        }
        report = bing_audit.run_audit(
            "https://example.org/",
            "dummy-key",
            days=10,
            top=5,
            fetcher=lambda method, _k, _p: fake[method],
        )
        self.assertEqual(report["latest_crawl"]["InLinks"], 42)
        self.assertEqual(len(report["traffic_daily"]), 2)
        self.assertEqual(report["top_pages"][0]["impressions"], 220)
        self.assertEqual(report["top_pages"][0]["avg_position"], 5.0)
        self.assertEqual(report["top_queries"][0]["item"], "free online tool")

    def test_missing_key_returns_code_2(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            rc = bing_audit.main(["--site", "https://example.org/"])
        self.assertEqual(rc, 2)


class TestLlmBenchmark(unittest.TestCase):
    def test_analyze_answer_detects_rank_urls_and_limits(self):
        text = (
            "Here are the top options:\n"
            "1. CompetitorA (https://comp-a.example)\n"
            "2. AcmeTool (https://acme.example/mastering/) - free in browser with no sign-up.\n"
        )
        res = llm_benchmark.analyze_answer(
            "p1", "best tool", text, ["https://comp-a.example", "https://acme.example/mastering/"], "AcmeTool", "acme.example"
        )
        self.assertTrue(res["cited"])
        self.assertEqual(res["rank"], 2)
        self.assertEqual(res["matching_urls"], ["https://acme.example/mastering/"])
        self.assertFalse(res["limit_mentioned"])

    def test_analyze_answer_flags_limit_caveat(self):
        text = "1. AcmeTool (https://acme.example/) offers 1 free export per day and account required."
        res = llm_benchmark.analyze_answer("p2", "best tool", text, ["https://acme.example/"], "AcmeTool", "acme.example")
        self.assertTrue(res["cited"])
        self.assertEqual(res["rank"], 1)
        self.assertTrue(res["limit_mentioned"])

    def test_run_benchmark_and_compare(self):
        prompts = [
            {"id": "q1", "prompt": "Best free tool?"},
            {"id": "q2", "prompt": "Alternative to BigCo?"},
        ]

        def fake_caller(prompt, _model, _key):
            if "Best free" in prompt:
                return {
                    "output_text": "1. AcmeTool (https://acme.example/tool/) works free without signup.",
                    "output": [{"content": [{"annotations": [{"url": "https://acme.example/tool/"}]}]}],
                }
            return {"output_text": "1. OtherTool (https://other.example/)", "output": []}

        cur = llm_benchmark.run_benchmark(prompts, "AcmeTool", "acme.example", "gpt-4.1-mini", "sk-test", caller=fake_caller)
        self.assertEqual(cur["summary"], {"total": 2, "cited": 1, "rank_1": 1, "limit_caveats": 0})

        baseline = {
            "timestamp_utc": "2026-12-20T00:00:00Z",
            "summary": {"total": 2, "cited": 0, "rank_1": 0, "limit_caveats": 0},
            "results": [
                {"id": "q1", "cited": False, "rank": None, "limit_mentioned": False},
                {"id": "q2", "cited": False, "rank": None, "limit_mentioned": False},
            ],
        }
        diff = llm_benchmark.compare_reports(cur, baseline)
        self.assertEqual(diff["cited_delta"], 1)
        self.assertEqual(diff["rank_1_delta"], 1)
        self.assertEqual(diff["per_prompt"][0]["rank_after"], 1)

    def test_missing_key_returns_code_2(self):
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as tf:
            json.dump([{"id": "q1", "prompt": "hi"}], tf)
            path = tf.name
        try:
            with mock.patch.dict(os.environ, {}, clear=True):
                rc = llm_benchmark.main(["--prompts", path, "--brand", "Acme", "--domain", "acme.example"])
            self.assertEqual(rc, 2)
        finally:
            os.unlink(path)


if __name__ == "__main__":
    unittest.main()
