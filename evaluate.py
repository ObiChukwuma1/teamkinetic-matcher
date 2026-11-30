
from src.data_loader import load_opportunities
from src.cases import CASE_A, CASE_B
from src.matcher import match_opportunities
from src.baseline import baseline_match


def compare_methods(name, volunteer, opportunities):

    intelligent = match_opportunities(
        volunteer,
        opportunities
    )

    baseline = baseline_match(
        volunteer,
        opportunities
    )

    baseline_scores = {
        result.opportunity.id: result.score
        for result in baseline
    }

    intelligent_results = (
        intelligent.recommendations
        + intelligent.other_eligible
    )

    print(f"\n{name}")
    print("=" * 75)

    print(
        f"{'Opportunity':30}"
        f"{'Baseline':>15}"
        f"{'Intelligent':>15}"
    )

    print("-" * 75)

    for result in intelligent_results:

        opportunity = result.opportunity

        baseline_score = baseline_scores[
            opportunity.id
        ]

        print(
            f"{opportunity.title:30}"
            f"{baseline_score:>15.2f}"
            f"{result.score:>15.2f}"
        )

    baseline_positive = sum(
        result.score > 0
        for result in baseline
    )

    intelligent_positive = sum(
        result.score > 0
        for result in intelligent_results
    )

    print("\nPositive preference matches:")

    print(f"Baseline: {baseline_positive}")
    print(f"Intelligent: {intelligent_positive}")


if __name__ == "__main__":

    opportunities = load_opportunities()

    compare_methods(
        "CASE A: Online allowed",
        CASE_A,
        opportunities
    )

    compare_methods(
        "CASE B: In-person only",
        CASE_B,
        opportunities
    )
