
from dataclasses import replace

import pytest

from src.models import (
    MatchStatus,
    SafeguardingStatus
)

from src.cases import CASE_A, CASE_B
from src.data_loader import load_opportunities
from src.constraints import check_constraints
from src.semantic import extract_concepts
from src.ranking import calculate_score
from src.matcher import match_opportunities
from src.baseline import baseline_match


@pytest.fixture
def opportunities():
    return load_opportunities()


@pytest.fixture
def roles(opportunities):
    return {
        opportunity.title: opportunity
        for opportunity in opportunities
    }



def test_case_a(opportunities):

    response = match_opportunities(
        CASE_A,
        opportunities
    )

    titles = [
        result.opportunity.title
        for result in response.recommendations
    ]

    assert titles == [
        "Digital access buddy",
        "Digital skills facilitator",
        "Food parcel packer"
    ]

    assert len(response.unconfirmed) == 2
    assert len(response.excluded) == 2


def test_case_b(opportunities):

    response = match_opportunities(
        CASE_B,
        opportunities
    )

    titles = [
        result.opportunity.title
        for result in response.recommendations
    ]

    assert titles == [
        "Digital skills facilitator",
        "Food parcel packer"
    ]

    assert len(response.unconfirmed) == 2
    assert len(response.excluded) == 3



def test_online_restriction(roles):

    result = check_constraints(
        CASE_B,
        roles["Digital access buddy"]
    )

    assert result.status == MatchStatus.EXCLUDED


def test_daytime_restriction(roles):

    result = check_constraints(
        CASE_A,
        roles["Community café host"]
    )

    assert result.status == MatchStatus.EXCLUDED


def test_distance_exceeded(roles):

    result = check_constraints(
        CASE_A,
        roles["Conversation partner"]
    )

    assert result.status == MatchStatus.EXCLUDED


def test_distance_boundary(roles):

    opportunity = replace(
        roles["Food parcel packer"],
        distance_miles=3.0
    )

    result = check_constraints(
        CASE_A,
        opportunity
    )

    assert result.status == MatchStatus.ELIGIBLE


def test_distance_just_above_boundary(roles):

    opportunity = replace(
        roles["Food parcel packer"],
        distance_miles=3.01
    )

    result = check_constraints(
        CASE_A,
        opportunity
    )

    assert result.status == MatchStatus.EXCLUDED


def test_missing_distance(roles):

    result = check_constraints(
        CASE_A,
        roles["Form-filling volunteer"]
    )

    assert result.status == MatchStatus.UNCONFIRMED


def test_unknown_safeguarding(roles):

    result = check_constraints(
        CASE_A,
        roles["Youth reading mentor"]
    )

    assert result.status == MatchStatus.UNCONFIRMED


def test_verified_safeguarding(roles):

    volunteer = replace(
        CASE_A,
        safeguarding_status=SafeguardingStatus.VERIFIED
    )

    result = check_constraints(
        volunteer,
        roles["Youth reading mentor"]
    )

    assert result.status == MatchStatus.ELIGIBLE


def test_failure_overrides_uncertainty(roles):

    opportunity = replace(
        roles["Youth reading mentor"],
        distance_miles=5.0
    )

    result = check_constraints(
        CASE_A,
        opportunity
    )

    assert result.status == MatchStatus.EXCLUDED



@pytest.mark.parametrize(
    "text, expected",
    [
        ("Help adults get online", "digital_support"),
        ("Teach smartphone basics", "digital_support"),
        ("Help with online forms", "digital_support"),
        ("Support adults individually", "one_to_one"),
        ("One-to-one support", "one_to_one"),
        ("Lead a group session", "group_support")
    ]
)
def test_semantic_matching(text, expected):

    concepts = extract_concepts(text)

    assert expected in concepts


def test_unrelated_concepts():

    concepts = extract_concepts(
        "Pack parcels alongside a small team"
    )

    assert "digital_support" not in concepts
    assert "one_to_one" not in concepts



def test_full_preference_match():

    score = calculate_score(
        {"digital_support", "one_to_one"},
        {"digital_support", "one_to_one"}
    )

    assert score == pytest.approx(1.0)


def test_partial_preference_match():

    score = calculate_score(
        {"digital_support", "one_to_one"},
        {"digital_support", "group_support"}
    )

    assert score == pytest.approx(0.6)


def test_no_preference_match():

    score = calculate_score(
        {"digital_support", "one_to_one"},
        {"teamwork"}
    )

    assert score == 0.0


def test_ranking_order(opportunities):

    response = match_opportunities(
        CASE_A,
        opportunities
    )

    scores = [
        result.score
        for result in response.recommendations
    ]

    assert scores == sorted(
        scores,
        reverse=True
    )


def test_only_eligible_recommendations(opportunities):

    response = match_opportunities(
        CASE_A,
        opportunities
    )

    assert all(
        result.status == MatchStatus.ELIGIBLE
        for result in response.recommendations
    )


def test_recommendation_limit(opportunities):

    response = match_opportunities(
        CASE_A,
        opportunities,
        top_k=1
    )

    assert len(response.recommendations) == 1
    assert len(response.other_eligible) == 2


def test_invalid_recommendation_limit(opportunities):

    with pytest.raises(ValueError):

        match_opportunities(
            CASE_A,
            opportunities,
            top_k=4
        )


def test_missing_distance_explanation(opportunities):

    response = match_opportunities(
        CASE_A,
        opportunities
    )

    result = next(
        result
        for result in response.unconfirmed
        if result.opportunity.title
        == "Form-filling volunteer"
    )

    assert any(
        "Travel distance is not recorded" in reason
        for reason in result.reasons
    )


def test_baseline_comparison(opportunities):

    baseline = baseline_match(
        CASE_A,
        opportunities
    )

    intelligent = match_opportunities(
        CASE_A,
        opportunities
    )

    intelligent_results = (
        intelligent.recommendations
        + intelligent.other_eligible
    )

    baseline_positive = sum(
        result.score > 0
        for result in baseline
    )

    intelligent_positive = sum(
        result.score > 0
        for result in intelligent_results
    )

    assert baseline_positive == 0
    assert intelligent_positive == 2


def test_all_opportunities_accounted_for(opportunities):

    response = match_opportunities(
        CASE_A,
        opportunities
    )

    results = (
        response.recommendations
        + response.unconfirmed
        + response.excluded
        + response.other_eligible
    )

    ids = [
        result.opportunity.id
        for result in results
    ]

    assert len(ids) == len(opportunities)
    assert len(set(ids)) == len(opportunities)
