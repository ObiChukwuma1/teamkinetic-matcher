
import re


CONCEPT_MAP = {
    "digital_support": [
        "digital support",
        "digital skills",
        "get online",
        "online forms",
        "smartphone",
        "computer",
        "technology",
        "digital access"
    ],

    "one_to_one": [
        "one to one",
        "individually",
        "individual support",
        "individual assistance"
    ],

    "group_support": [
        "group session",
        "group activities",
        "group support"
    ],

    "teamwork": [
        "small team",
        "teamwork",
        "working together"
    ],

    "literacy_support": [
        "young readers",
        "reading",
        "literacy"
    ],

    "language_support": [
        "practise english",
        "language support",
        "conversation partner"
    ],

    "community_support": [
        "welcome visitors",
        "serve refreshments",
        "food parcels",
        "pack parcels"
    ]
}


def normalise_text(text: str) -> str:

    text = text.lower()

    text = re.sub(r"[^\w\s]", " ", text)

    text = re.sub(r"\s+", " ", text)

    return text.strip()


def extract_concepts(text: str) -> set[str]:

    normalised = normalise_text(text)

    concepts = set()

    for concept, phrases in CONCEPT_MAP.items():

        for phrase in phrases:

            pattern = (
                r"\b"
                + re.escape(normalise_text(phrase))
                + r"\b"
            )

            if re.search(pattern, normalised):

                concepts.add(concept)

                break

    return concepts


def get_volunteer_concepts(
    interests: list[str]
) -> set[str]:

    concepts = set()

    for interest in interests:

        concepts.update(
            extract_concepts(interest)
        )

    return concepts


def get_opportunity_concepts(
    title: str,
    description: str
) -> set[str]:

    text = f"{title} {description}"

    return extract_concepts(text)
