"""Opportunity assessment primitives."""

from .scoring import (
    SCORE_VERSION,
    Evidence,
    OpportunityScore,
    OpportunitySignals,
    dimension_guide,
    score_opportunity,
)

__all__ = [
    "SCORE_VERSION",
    "Evidence",
    "OpportunityScore",
    "OpportunitySignals",
    "dimension_guide",
    "score_opportunity",
]
