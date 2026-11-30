
from src.data_loader import load_opportunities
from src.cases import CASE_A, CASE_B
from src.matcher import match_opportunities


opportunities = load_opportunities()


def run_case(name, volunteer):

    print(f"\n{'=' * 50}")
    print(name)
    print(f"{'=' * 50}")

    response = match_opportunities(
        volunteer,
        opportunities
    )

    print("\nTOP RECOMMENDATIONS")

    if not response.recommendations:
        print("No confirmed recommendations.")

    for position, result in enumerate(
        response.recommendations,
        start=1
    ):

        print(
            f"\n{position}. "
            f"{result.opportunity.title}"
        )

        print(f"Score: {result.score:.2f}")

        for reason in result.reasons:
            print(f"  - {reason}")

    print("\nNEEDS VERIFICATION")

    for result in response.unconfirmed:

        print(f"\n{result.opportunity.title}")

        for reason in result.reasons:
            print(f"  - {reason}")

    print("\nEXCLUDED OPPORTUNITIES")

    for result in response.excluded:

        print(f"\n{result.opportunity.title}")

        for reason in result.reasons:
            print(f"  - {reason}")

    print("\nSUMMARY")

    print(
        "Recommendations:",
        len(response.recommendations)
    )

    print(
        "Unconfirmed:",
        len(response.unconfirmed)
    )

    print(
        "Excluded:",
        len(response.excluded)
    )

    print(
        "Other eligible:",
        len(response.other_eligible)
    )


if __name__ == "__main__":

    run_case(
        "CASE A: Online allowed",
        CASE_A
    )

    run_case(
        "CASE B: In-person only",
        CASE_B
    )
