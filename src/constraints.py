
from src.models import (
    Volunteer,
    Opportunity,
    MatchResult,
    MatchStatus,
    SafeguardingStatus
)


def check_constraints(
    volunteer: Volunteer,
    opportunity: Opportunity
) -> MatchResult:

    failures = []
    uncertainties = []

    # 1. Check availability
    if opportunity.day not in volunteer.available_days:
        failures.append(
            f"Volunteer is unavailable on {opportunity.day}."
        )

    if opportunity.time != volunteer.available_time:
        failures.append(
            f"Opportunity takes place during the "
            f"{opportunity.time}."
        )

    # 2. Check volunteering mode
    if opportunity.mode == "online":
        if not volunteer.online_allowed:
            failures.append(
                "Volunteer cannot participate online."
            )

    # 3. Check travel distance
    elif opportunity.mode == "in_person":

        if opportunity.distance_miles is None:
            uncertainties.append(
                "Travel distance is not recorded."
            )

        elif (
            opportunity.distance_miles
            > volunteer.max_distance_miles
        ):
            failures.append(
                f"Distance of {opportunity.distance_miles} "
                f"miles exceeds the volunteer's "
                f"{volunteer.max_distance_miles}-mile limit."
            )

    else:
        uncertainties.append(
            "Volunteering mode is unknown."
        )

    # 4. Check eligibility requirements
    for requirement in opportunity.requirements:

        if requirement == "verified_safeguarding_clearance":

            if (
                volunteer.safeguarding_status
                != SafeguardingStatus.VERIFIED
            ):
                uncertainties.append(
                    "Safeguarding clearance requires verification."
                )

        else:
            uncertainties.append(
                f"Requirement needs checking: {requirement}."
            )

    # 5. Determine final status
    if failures:
        return MatchResult(
            opportunity=opportunity,
            status=MatchStatus.EXCLUDED,
            reasons=failures + uncertainties
        )

    if uncertainties:
        return MatchResult(
            opportunity=opportunity,
            status=MatchStatus.UNCONFIRMED,
            reasons=uncertainties
        )

    return MatchResult(
        opportunity=opportunity,
        status=MatchStatus.ELIGIBLE,
        reasons=[
            "All recorded hard constraints are satisfied."
        ]
    )
