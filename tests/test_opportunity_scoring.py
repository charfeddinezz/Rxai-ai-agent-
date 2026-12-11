from __future__ import annotations

import unittest
from decimal import Decimal

from rxai.opportunities import (
    Evidence,
    OpportunitySignals,
    dimension_guide,
    score_opportunity,
)


class OpportunityScoringTests(unittest.TestCase):
    def test_high_demand_and_monetization_improve_score(self) -> None:
        baseline = OpportunitySignals(3, 3, 3, 3, 3, 3, 3, 3)
        strong = OpportunitySignals(5, 3, 3, 3, 5, 3, 3, 3)
        self.assertEqual(score_opportunity(baseline).score, Decimal("50.00"))
        self.assertGreater(score_opportunity(strong).score, score_opportunity(baseline).score)

    def test_riskier_cost_and_legal_inputs_raise_risk_and_lower_score(self) -> None:
        safer = OpportunitySignals(4, 1, 1, 1, 4, 1, 1, 1)
        riskier = OpportunitySignals(4, 5, 5, 5, 4, 5, 5, 5)
        safe_score = score_opportunity(safer)
        risk_score = score_opportunity(riskier)
        self.assertGreater(safe_score.score, risk_score.score)
        self.assertLess(safe_score.risk_score, risk_score.risk_score)

    def test_scores_are_bounded(self) -> None:
        best = OpportunitySignals(5, 1, 1, 1, 5, 1, 1, 1)
        worst = OpportunitySignals(1, 5, 5, 5, 1, 5, 5, 5)
        self.assertEqual(score_opportunity(best).score, Decimal("100.00"))
        self.assertEqual(score_opportunity(worst).score, Decimal("0.00"))

    def test_evidence_is_counted_by_unique_source_url(self) -> None:
        first = Evidence("https://example.com/report", "Report", "2026-12-08")
        duplicate = Evidence("https://example.com/report", "Same report", "2026-12-08")
        second = Evidence("https://example.org/data", "Dataset", "2026-12-08")
        signals = OpportunitySignals(3, 3, 3, 3, 3, 3, 3, 3, (first, duplicate, second))
        self.assertEqual(score_opportunity(signals).evidence_source_count, 2)

    def test_invalid_ratings_are_rejected(self) -> None:
        with self.assertRaises(ValueError):
            OpportunitySignals(0, 3, 3, 3, 3, 3, 3, 3)
        with self.assertRaises(TypeError):
            OpportunitySignals(True, 3, 3, 3, 3, 3, 3, 3)

    def test_evidence_requires_safe_absolute_https_url_and_provenance(self) -> None:
        with self.assertRaises(ValueError):
            Evidence("http://example.com", "Example", "2026-12-08")
        with self.assertRaises(ValueError):
            Evidence("https://user:secret@example.com", "Example", "2026-12-08")
        with self.assertRaises(ValueError):
            Evidence("https://example.com/report?access_token=secret", "Example", "2026-12-08")
        with self.assertRaises(ValueError):
            Evidence("https://example.com", "", "2026-12-08")
        with self.assertRaises(ValueError):
            Evidence("https://example.com", "Example", "not-a-date")

    def test_ratings_are_documented_and_score_is_not_a_revenue_estimate(self) -> None:
        self.assertEqual(set(dimension_guide()), {
            "demand", "competition", "startup_cost", "operating_cost",
            "monetization_potential", "time_to_launch", "difficulty", "legal_risk",
        })
        result = score_opportunity(OpportunitySignals(3, 3, 3, 3, 3, 3, 3, 3))
        self.assertIn("not a revenue forecast", result.interpretation.lower())
        self.assertFalse(hasattr(result, "revenue"))


if __name__ == "__main__":
    unittest.main()
