
from src.models import (
    Volunteer,
    MatchResult,
    MatchStatus
)

from src.semantic import (
    get_volunteer_concepts,
    get_opportunity_concepts
)


def format_concept(concept: str) -> str:

    labels = {
        "digital_support": "digital support",
        "one_to_one": "one-to-one support",
        "group_support": "group support",
        "teamwork": "teamwork",
        "literacy_support": "literacy support",
        "language_support": "language support",
        "community_support": "community support"
    }

    return labels.get(
        concept,
        concept.replace("_", " ")
    )


def generate_explanation(
    volunteer: Volunteer,
    result: MatchResult
) -> list[str]:

    opportunity = result.opportunity

    # Preserve the reasons from constraint checking
    reasons = result.reasons.copy()

    volunteer_concepts = get_volunteer_concepts(
        volunteer.interests
    )

    opportunity_concepts = get_opportunity_concepts(
        opportunity.title,
        opportunity.description
    )

    # Identify matched and unmatched preferences
    matched = volunteer_concepts.intersection(
        opportunity_concepts
    )

    unmatched = volunteer_concepts.difference(
        opportunity_concepts
    )

    # 1. Explain matched preferences
    if matched:

        labels = [
            format_concept(concept)
            for concept in sorted(matched)
        ]

        reasons.append(
            "Inferred preference matches: "
            + ", ".join(labels)
            + "."
        )

    elif volunteer_concepts:

        reasons.append(
            "No stated preference matches were "
            "identified by the concept dictionary."
        )

    else:

        reasons.append(
            "No recognised volunteer preference "
            "concepts were available for scoring."
        )

    # 2. Explain unmatched preferences
    if unmatched:

        labels = [
            format_concept(concept)
            for concept in sorted(unmatched)
        ]

        reasons.append(
            "Preferences not identified in the role: "
            + ", ".join(labels)
            + "."
        )

    # 3. Explain participation format
    if "group_support" in opportunity_concepts:

        reasons.append(
            "The role involves a group activity."
        )

    if "teamwork" in opportunity_concepts:

        reasons.append(
            "The role involves working with a team."
        )

    # 4. Explain confirmed feasibility
    if result.status == MatchStatus.ELIGIBLE:

        reasons.append(
            f"Available on {opportunity.day} "
            f"during the {opportunity.time}."
        )

        if opportunity.mode == "online":

            reasons.append(
                "Online participation is permitted."
            )

        elif opportunity.mode == "in_person":

            reasons.append(
                f"Located {opportunity.distance_miles} "
                "mile(s) away, within the travel limit."
            )

        if not opportunity.requirements:

            reasons.append(
                "No additional requirements are listed."
            )

        # Identify viable but low-relevance options
        if result.score == 0.0:

            reasons.append(
                "Feasible fallback option, but no "
                "recognised preference match."
            )

    # 5. Explain outstanding verification
    elif result.status == MatchStatus.UNCONFIRMED:

        reasons.append(
            "Do not treat this as a confirmed match "
            "until the outstanding information "
            "has been verified."
        )

    return reasons
