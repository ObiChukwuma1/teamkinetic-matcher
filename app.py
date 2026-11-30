
import streamlit as st

from src.models import Volunteer, SafeguardingStatus
from src.cases import CASE_A, CASE_B
from src.data_loader import load_opportunities
from src.matcher import match_opportunities
from src.baseline import baseline_match
from src.semantic import get_volunteer_concepts


st.set_page_config(
    page_title="Volunteer Opportunity Matcher",
    page_icon="🤝",
    layout="wide"
)


@st.cache_data
def get_opportunities():
    return load_opportunities()


opportunities = get_opportunities()


st.title("Volunteer Opportunity Matcher")

st.caption(
    "Intelligent brokerage prototype | "
    "TeamKinetic × Nottingham Trent University"
)

st.write(
    "Discover suitable volunteering opportunities "
    "based on your interests, availability and "
    "participation requirements."
)


# ------------------------------------------
# Sidebar: volunteer input
# ------------------------------------------

st.sidebar.header("Volunteer profile")

scenario = st.sidebar.radio(
    "Select scenario",
    ["Case A", "Case B", "Custom profile"]
)

base = CASE_B if scenario == "Case B" else CASE_A

st.sidebar.caption(
    "Edit the profile below to explore "
    "different matching conditions."
)

interests_text = st.sidebar.text_area(
    "Interests and preferences",
    value=", ".join(base.interests),
    key=f"{scenario}_interests"
)

interests = [
    interest.strip()
    for interest in interests_text.split(",")
    if interest.strip()
]

days = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday"
]

available_days = st.sidebar.multiselect(
    "Available days",
    options=days,
    default=base.available_days,
    key=f"{scenario}_days"
)

available_time = st.sidebar.selectbox(
    "Available time",
    ["daytime", "evening"],
    index=1 if base.available_time == "evening" else 0,
    key=f"{scenario}_time"
)

max_distance = st.sidebar.number_input(
    "Maximum travel distance (miles)",
    min_value=0.0,
    value=float(base.max_distance_miles),
    step=0.5,
    key=f"{scenario}_distance"
)

online_allowed = st.sidebar.checkbox(
    "Online participation allowed",
    value=base.online_allowed,
    key=f"{scenario}_online"
)

safeguarding_status = st.sidebar.selectbox(
    "Safeguarding clearance",
    options=list(SafeguardingStatus),
    index=list(SafeguardingStatus).index(
        base.safeguarding_status
    ),
    format_func=lambda status: (
        status.value.replace("_", " ").title()
    ),
    key=f"{scenario}_safeguarding"
)


# ------------------------------------------
# Preference weights
# ------------------------------------------

st.sidebar.subheader("Preference weights")

digital_weight = st.sidebar.slider(
    "Digital support importance",
    min_value=0,
    max_value=100,
    value=60,
    step=5,
    key=f"{scenario}_weight"
)

one_to_one_weight = 100 - digital_weight

st.sidebar.write(
    f"One-to-one support: {one_to_one_weight}%"
)

weights = {
    "digital_support": digital_weight / 100,
    "one_to_one": one_to_one_weight / 100
}


# ------------------------------------------
# Construct volunteer profile
# ------------------------------------------

volunteer = Volunteer(
    interests=interests,
    available_days=available_days,
    available_time=available_time,
    max_distance_miles=max_distance,
    online_allowed=online_allowed,
    safeguarding_status=safeguarding_status
)


# ------------------------------------------
# Execute matching service
# ------------------------------------------

response = match_opportunities(
    volunteer,
    opportunities,
    weights=weights
)

recognised_concepts = get_volunteer_concepts(
    volunteer.interests
)

if not recognised_concepts:
    st.warning(
        "No recognised preference concepts were found. "
        "Results reflect feasibility rather than "
        "meaningful preference matching."
    )


# ------------------------------------------
# Summary metrics
# ------------------------------------------

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Recommendations",
    len(response.recommendations)
)

col2.metric(
    "Needs verification",
    len(response.unconfirmed)
)

col3.metric(
    "Excluded",
    len(response.excluded)
)

col4.metric(
    "Other eligible",
    len(response.other_eligible)
)

st.divider()


# ------------------------------------------
# Result tabs
# ------------------------------------------

(
    recommendations_tab,
    unconfirmed_tab,
    excluded_tab,
    baseline_tab,
    dataset_tab
) = st.tabs([
    "Recommendations",
    "Needs verification",
    "Excluded",
    "Baseline comparison",
    "Opportunity dataset"
])


# ------------------------------------------
# Recommendations
# ------------------------------------------

with recommendations_tab:

    st.subheader("Ranked recommendations")

    st.caption(
        "Scores represent weighted preference coverage, "
        "not the probability of a successful placement."
    )

    if not response.recommendations:
        st.info("No confirmed recommendations found.")

    for position, result in enumerate(
        response.recommendations,
        start=1
    ):

        opportunity = result.opportunity

        with st.container(border=True):

            left, right = st.columns([4, 1])

            left.subheader(
                f"{position}. {opportunity.title}"
            )

            right.metric(
                "Fit score",
                f"{result.score:.0%}"
            )

            st.progress(float(result.score))

            if result.score == 0:
                st.warning(
                    "Feasible fallback — no recognised "
                    "preference match."
                )

            st.write(opportunity.description)

            st.markdown("**Why this opportunity?**")

            for reason in result.reasons:
                st.markdown(f"- {reason}")

    if response.other_eligible:

        with st.expander("Other eligible opportunities"):

            for result in response.other_eligible:

                st.markdown(
                    f"**{result.opportunity.title}**"
                )

                for reason in result.reasons:
                    st.markdown(f"- {reason}")


# ------------------------------------------
# Unconfirmed opportunities
# ------------------------------------------

with unconfirmed_tab:

    st.subheader("Opportunities requiring verification")

    st.info(
        "These opportunities are not confirmed matches. "
        "Additional information is required before "
        "a referral can be made."
    )

    if not response.unconfirmed:
        st.write("No outstanding verification requirements.")

    for result in response.unconfirmed:

        with st.container(border=True):

            st.markdown(
                f"### {result.opportunity.title}"
            )

            st.write(result.opportunity.description)

            for reason in result.reasons:
                st.markdown(f"- {reason}")


# ------------------------------------------
# Excluded opportunities
# ------------------------------------------

with excluded_tab:

    st.subheader("Excluded opportunities")

    st.caption(
        "These opportunities conflict with at least "
        "one known hard constraint."
    )

    if not response.excluded:
        st.write("No excluded opportunities.")

    for result in response.excluded:

        with st.expander(
            result.opportunity.title
        ):

            for reason in result.reasons:
                st.markdown(f"- {reason}")


# ------------------------------------------
# Baseline comparison
# ------------------------------------------

with baseline_tab:

    st.subheader("Keyword vs concept-based matching")

    st.write(
        "Both approaches apply identical hard constraints. "
        "The difference is how they recognise "
        "preference matches."
    )

    baseline_results = baseline_match(
        volunteer,
        opportunities,
        weights=weights
    )

    baseline_scores = {
        result.opportunity.id: result.score
        for result in baseline_results
    }

    intelligent_results = (
        response.recommendations
        + response.other_eligible
    )

    comparison = [
        {
            "Opportunity": result.opportunity.title,
            "Keyword baseline": baseline_scores[
                result.opportunity.id
            ],
            "Concept-based matcher": result.score
        }
        for result in intelligent_results
    ]

    if comparison:

        st.dataframe(
            comparison,
            hide_index=True,
            use_container_width=True
        )

        st.bar_chart(
            comparison,
            x="Opportunity",
            y=[
                "Keyword baseline",
                "Concept-based matcher"
            ]
        )

    else:
        st.info("No eligible opportunities to compare.")

    baseline_positive = sum(
        result.score > 0
        for result in baseline_results
    )

    intelligent_positive = sum(
        result.score > 0
        for result in intelligent_results
    )

    b1, b2 = st.columns(2)

    b1.metric(
        "Baseline positive matches",
        baseline_positive
    )

    b2.metric(
        "Concept-based positive matches",
        intelligent_positive
    )

    st.caption(
        "This is an illustrative comparison, not an "
        "independent evaluation of recommendation accuracy."
    )


# ------------------------------------------
# Original opportunity dataset
# ------------------------------------------

with dataset_tab:

    st.subheader("Source opportunity records")

    st.caption(
        "Missing information is preserved rather "
        "than replaced with assumed values."
    )

    dataset = [
        {
            "Title": opportunity.title,
            "Description": opportunity.description,
            "Day": opportunity.day,
            "Time": opportunity.time,
            "Mode": opportunity.mode,
            "Distance (miles)": (
                opportunity.distance_miles
            ),
            "Requirements": (
                ", ".join(opportunity.requirements)
                or "None listed"
            )
        }
        for opportunity in opportunities
    ]

    st.dataframe(
        dataset,
        hide_index=True,
        use_container_width=True
    )


st.divider()

st.caption(
    "Research prototype · Rule-based constraints · "
    "Concept-based NLP · Explainable weighted ranking"
)
