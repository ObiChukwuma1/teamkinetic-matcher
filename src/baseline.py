
import re

from src.models import (
    Volunteer,
    Opportunity,
    MatchResult,
    MatchStatus
)

from src.constraints import check_constraints
from src.semantic import (
    normalise_text,
    extract_concepts
)
from src.ranking import DEFAULT_WEIGHTS


def keyword_score(
    interests: list[str],
    opportunity: Opportunity,
    weights: dict[str, float] | None = None
) -> float:

    if weights is None:
        weights = DEFAULT_WEIGHTS

    text = normalise_text(
        f"{opportunity.title} "
        f"{opportunity.description}"
    )

    total_weight = 0.0
    matched_weight = 0.0

    for interest in interests:

        phrase = normalise_text(interest)

        if not phrase:
            continue

        concepts = extract_concepts(interest)

        weight = sum(
            weights.get(concept, 1.0)
            for concept in concepts
        ) if concepts else 1.0

        total_weight += weight

        pattern = (
            r"\b"
            + re.escape(phrase)
            + r"\b"
        )

        if re.search(pattern, text):

            matched_weight += weight

    if total_weight == 0:
        return 0.0

    return round(
        matched_weight / total_weight,
        4
    )


def baseline_match(
    volunteer: Volunteer,
    opportunities: list[Opportunity],
    weights: dict[str, float] | None = None
) -> list[MatchResult]:

    results = []

    for opportunity in opportunities:

        result = check_constraints(
            volunteer,
            opportunity
        )

        if result.status != MatchStatus.ELIGIBLE:
            continue

        result.score = keyword_score(
            volunteer.interests,
            opportunity,
            weights
        )

        results.append(result)

    return sorted(
        results,
        key=lambda result: (
            -result.score,
            result.opportunity.id
        )
    )
