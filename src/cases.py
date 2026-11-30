
from dataclasses import replace

from src.models import Volunteer, SafeguardingStatus


CASE_A = Volunteer(
    interests=["one-to-one support", "digital support"],
    available_days=[
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday"
    ],
    available_time="evening",
    max_distance_miles=3.0,
    online_allowed=True,
    safeguarding_status=SafeguardingStatus.UNKNOWN
)


CASE_B = replace(
    CASE_A,
    online_allowed=False
)
