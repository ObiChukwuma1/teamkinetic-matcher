
from dataclasses import dataclass, field
from typing import Optional
from enum import Enum


class MatchStatus(str, Enum):
    ELIGIBLE = "eligible"
    UNCONFIRMED = "unconfirmed"
    EXCLUDED = "excluded"


class SafeguardingStatus(str, Enum):
    VERIFIED = "verified"
    UNKNOWN = "unknown"
    NOT_VERIFIED = "not_verified"


@dataclass
class Volunteer:
    interests: list[str]
    available_days: list[str]
    available_time: str
    max_distance_miles: float
    online_allowed: bool
    safeguarding_status: SafeguardingStatus


@dataclass
class Opportunity:
    id: int
    title: str
    description: str
    day: str
    time: str
    mode: str
    distance_miles: Optional[float]
    requirements: list[str]


@dataclass
class MatchResult:
    opportunity: Opportunity
    status: MatchStatus
    score: Optional[float] = None
    reasons: list[str] = field(default_factory=list)


@dataclass
class MatchingResponse:
    recommendations: list[MatchResult]
    unconfirmed: list[MatchResult]
    excluded: list[MatchResult]
    other_eligible: list[MatchResult] = field(
        default_factory=list
    )
