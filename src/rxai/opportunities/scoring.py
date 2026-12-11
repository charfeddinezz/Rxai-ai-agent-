"""Deterministic, evidence-aware opportunity scoring.

The score is a prioritization heuristic, not an earnings forecast. No actual or
estimated revenue is produced by this module.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from urllib.parse import parse_qsl, urlparse

SCORE_VERSION = "opportunity-v1"
_SCALE_MIN = 1
_SCALE_MAX = 5
_WEIGHTS: dict[str, Decimal] = {
    "demand": Decimal("0.20"),
    "competition": Decimal("0.10"),
    "startup_cost": Decimal("0.10"),
    "operating_cost": Decimal("0.10"),
    "monetization_potential": Decimal("0.20"),
    "time_to_launch": Decimal("0.10"),
    "difficulty": Decimal("0.10"),
    "legal_risk": Decimal("0.10"),
}
_BENEFICIAL = {"demand", "monetization_potential"}
_RISK_DIMENSIONS = (
    "competition",
    "startup_cost",
    "operating_cost",
    "time_to_launch",
    "difficulty",
    "legal_risk",
)


@dataclass(frozen=True, slots=True)
class Evidence:
    """A source reference attached to an assessment; the URL is never fetched here."""

    url: str
    source_name: str
    observed_at: str

    def __post_init__(self) -> None:
        if not isinstance(self.url, str) or not isinstance(self.source_name, str):
            raise TypeError("Evidence URL and source_name must be strings")
        if not isinstance(self.observed_at, str):
            raise TypeError("Evidence observed_at must be an ISO-8601 string")
        parsed = urlparse(self.url)
        if parsed.scheme != "https" or not parsed.netloc:
            raise ValueError("Evidence URLs must be absolute HTTPS URLs")
        if parsed.username or parsed.password:
            raise ValueError("Evidence URLs must not contain credentials")
        sensitive_keys = {"token", "access_token", "api_key", "key", "secret", "password", "signature"}
        if any(key.lower() in sensitive_keys for key, _ in parse_qsl(parsed.query, keep_blank_values=True)):
            raise ValueError("Evidence URLs must not contain secret-bearing query parameters")
        if not self.source_name.strip():
            raise ValueError("Evidence source_name cannot be empty")
        try:
            datetime.fromisoformat(self.observed_at.replace("Z", "+00:00"))
        except (TypeError, ValueError) as exc:
            raise ValueError("Evidence observed_at must be an ISO-8601 date or datetime") from exc


@dataclass(frozen=True, slots=True)
class OpportunitySignals:
    """Ordinal ratings from 1 to 5; see `dimension_guide()` for meanings."""

    demand: int
    competition: int
    startup_cost: int
    operating_cost: int
    monetization_potential: int
    time_to_launch: int
    difficulty: int
    legal_risk: int
    evidence: tuple[Evidence, ...] = ()

    def __post_init__(self) -> None:
        for name in _WEIGHTS:
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int):
                raise TypeError(f"{name} must be an integer from 1 to 5")
            if not _SCALE_MIN <= value <= _SCALE_MAX:
                raise ValueError(f"{name} must be an integer from 1 to 5")
        if not isinstance(self.evidence, tuple) or any(
            not isinstance(item, Evidence) for item in self.evidence
        ):
            raise TypeError("evidence must be a tuple of Evidence items")


@dataclass(frozen=True, slots=True)
class OpportunityScore:
    """A prioritization report; rating contributions are weighted 1–5 points."""

    score: Decimal
    risk_score: Decimal
    evidence_source_count: int
    rating_contributions: dict[str, Decimal]
    version: str = SCORE_VERSION
    interpretation: str = (
        "Prioritization heuristic only; not a revenue forecast or investment advice."
    )


def dimension_guide() -> dict[str, str]:
    """Return the rating direction for every input dimension."""
    return {
        "demand": "1 = very weak evidence of demand; 5 = strong evidence of demand (beneficial)",
        "competition": "1 = low competition; 5 = very high competition (risk)",
        "startup_cost": "1 = low startup cost; 5 = very high startup cost (risk)",
        "operating_cost": "1 = low ongoing cost; 5 = very high ongoing cost (risk)",
        "monetization_potential": "1 = weak plausible monetization; 5 = strong plausible monetization (beneficial, not guaranteed)",
        "time_to_launch": "1 = short time to launch; 5 = long time to launch (risk)",
        "difficulty": "1 = straightforward; 5 = very difficult (risk)",
        "legal_risk": "1 = low identified legal/platform risk; 5 = high/unclear risk (risk)",
    }


def score_opportunity(signals: OpportunitySignals) -> OpportunityScore:
    """Score an opportunity from documented ordinal signals, without predicting revenue."""
    if not isinstance(signals, OpportunitySignals):
        raise TypeError("signals must be OpportunitySignals")

    contributions: dict[str, Decimal] = {}
    weighted_rating = Decimal("0")
    for name, weight in _WEIGHTS.items():
        raw = Decimal(getattr(signals, name))
        effective = raw if name in _BENEFICIAL else Decimal("6") - raw
        contributions[name] = (effective * weight).quantize(
            Decimal("0.001"), rounding=ROUND_HALF_UP
        )
        weighted_rating += effective * weight

    # Map the weighted 1..5 rating to 0..100 and retain two decimal places.
    score = ((weighted_rating - Decimal("1")) * Decimal("25")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    mean_risk = sum(
        (Decimal(getattr(signals, name)) for name in _RISK_DIMENSIONS), Decimal("0")
    ) / Decimal(len(_RISK_DIMENSIONS))
    risk_score = ((mean_risk - Decimal("1")) * Decimal("25")).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )
    source_count = len({item.url for item in signals.evidence})

    return OpportunityScore(
        score=score,
        risk_score=risk_score,
        evidence_source_count=source_count,
        rating_contributions=contributions,
    )
