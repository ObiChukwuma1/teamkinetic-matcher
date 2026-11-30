
from dataclasses import replace

from src.models import (
    Volunteer,
    Opportunity,
    MatchStatus,
    MatchingResponse
)

from src.constraints import check_constraints
from src.ranking import rank_opportunities
from src.explanations import generate_explanation


def match_opportunities(
    volunteer: Volunteer,
    opportunities: list[Opportunity],
    weights: dict[str, float] | None = None,
    top_k: int = 3
) -> MatchingResponse:

    if not 0 <= top_k <= 3:
        raise ValueError(
            "top_k must be between 0 and 3."
        )

    # 1. Apply hard constraints
    results = [
        check_constraints(
            volunteer,
            opportunity
        )
        for opportunity in opportunities
    ]

    # 2. Rank eligible opportunities
    ranked = rank_opportunities(
        volunteer.interests,
        results,
        weights
    )

    # 3. Generate recommendation explanations
    explained_ranked = [
        replace(
            result,
            reasons=generate_explanation(
                volunteer,
                result
            )
        )
        for result in ranked
    ]

    # 4. Select the top recommendations
    recommendations = explained_ranked[:top_k]

    other_eligible = explained_ranked[top_k:]

    # 5. Collect unconfirmed opportunities
    unconfirmed = [
        replace(
            result,
            reasons=generate_explanation(
                volunteer,
                result
            )
        )
        for result in results
        if result.status == MatchStatus.UNCONFIRMED
    ]

    # 6. Collect excluded opportunities
    excluded = [
        result
        for result in results
        if result.status == MatchStatus.EXCLUDED
    ]

    # 7. Return the complete matching response
    return MatchingResponse(
        recommendations=recommendations,
        unconfirmed=unconfirmed,
        excluded=excluded,
        other_eligible=other_eligible
    )
