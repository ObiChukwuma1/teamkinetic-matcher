
from src.models import MatchResult, MatchStatus

from src.semantic import (
    get_volunteer_concepts,
    get_opportunity_concepts
)


DEFAULT_WEIGHTS = {
    "digital_support": 0.6,
    "one_to_one": 0.4
}


def calculate_score(
    volunteer_concepts: set[str],
    opportunity_concepts: set[str],
    weights: dict[str, float] | None = None
) -> float:

    if weights is None:
        weights = DEFAULT_WEIGHTS

    if not volunteer_concepts:
        return 0.0

    matched_concepts = (
        volunteer_concepts.intersection(
            opportunity_concepts
        )
    )

    total_weight = sum(
        weights.get(concept, 1.0)
        for concept in volunteer_concepts
    )

    matched_weight = sum(
        weights.get(concept, 1.0)
        for concept in matched_concepts
    )

    if total_weight == 0:
        return 0.0

    return round(
        matched_weight / total_weight,
        4
    )


def rank_opportunities(
    interests: list[str],
    results: list[MatchResult],
    weights: dict[str, float] | None = None
) -> list[MatchResult]:

    volunteer_concepts = get_volunteer_concepts(
        interests
    )

    eligible_results = []

    for result in results:

        if result.status != MatchStatus.ELIGIBLE:
            continue

        opportunity = result.opportunity

        opportunity_concepts = (
            get_opportunity_concepts(
                opportunity.title,
                opportunity.description
            )
        )

        result.score = calculate_score(
            volunteer_concepts,
            opportunity_concepts,
            weights
        )

        eligible_results.append(result)

    return sorted(
        eligible_results,
        key=lambda result: (
            -result.score,
            result.opportunity.id
        )
    )
