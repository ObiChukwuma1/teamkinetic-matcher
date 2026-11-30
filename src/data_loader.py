
import json
from pathlib import Path

from src.models import Opportunity


DATA_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "opportunities.json"
)


def load_opportunities() -> list[Opportunity]:

    with open(DATA_PATH, "r", encoding="utf-8") as file:
        records = json.load(file)

    return [
        Opportunity(**record)
        for record in records
    ]
