"""Offline tests: mock flow + risk rules. Run: python3 -m unittest discover tests"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from agent.client import CoinGeckoClient
from agent.report import check_token, memo_markdown, scout, scout_markdown
from agent.risk import score_pool, score_token_info, verdict


class TestMockFlow(unittest.TestCase):
    def test_check_memo(self):
        r = check_token(CoinGeckoClient(mock=True), "DeMoCat1111111111111111111111111111111111111")
        self.assertTrue(r["mock"])
        self.assertTrue(0 <= r["overall_score"] <= 100)
        memo = memo_markdown(r)
        self.assertIn("MOCK", memo)
        self.assertIn("DemoCat", memo)
        self.assertIn("Data sources", memo)

    def test_scout_ranking(self):
        r = scout(CoinGeckoClient(mock=True), min_liquidity=5000)
        names = [row["attrs"]["name"] for row in r["rows"]]
        self.assertNotIn("RUGX / SOL", names)  # below liquidity filter
        scores = [row["score"] for row in r["rows"]]
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertIn("MOCK", scout_markdown(r))


class TestRiskRules(unittest.TestCase):
    def test_thin_new_pool_scores_low(self):
        score, flags = score_pool({
            "reserve_in_usd": "800",
            "volume_usd": {"h24": "200000"},
            "price_change_percentage": {"h24": "900"},
            "pool_created_at": "2999-01-01T00:00:00Z",
        })
        self.assertLess(score, 35)
        self.assertTrue(any(f["level"] == "critical" for f in flags))

    def test_live_string_fields_not_misread(self):
        # Real API: mint_authority="no", is_honeypot="unknown" (strings).
        score, flags = score_token_info({
            "mint_authority": "no", "freeze_authority": "no",
            "is_honeypot": "unknown", "gt_score": 90,
            "holders": {"count": 100000,
                        "distribution_percentage": {"top_10": "20"}},
        })
        self.assertGreaterEqual(score, 90)
        self.assertFalse(any(f["level"] in ("critical", "high") for f in flags))

    def test_verdict_bands(self):
        self.assertIn("LOWER", verdict(90))
        self.assertIn("EXTREME", verdict(10))


if __name__ == "__main__":
    unittest.main()
