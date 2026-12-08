from typing import Literal
from pydantic import BaseModel, Field


class Person(BaseModel):
    person_id: str
    first_name: str
    role: Literal["caregiver", "child"]
    age: int
    min_supervision_age: int = 11


class Location(BaseModel):
    location_id: str
    label: str
    neighborhood: str


class Event(BaseModel):
    event_id: str
    person_id: str
    day: Literal["Mon", "Tue", "Wed", "Thu", "Fri"]
    title: str
    location_id: str
    start_mins: int = Field(ge=0, le=1440)
    end_mins: int = Field(ge=0, le=1440)
    needs_adult: bool = True
    transport_required: bool = True
    category: Literal["school", "work", "activity"] = "school"


class Availability(BaseModel):
    person_id: str
    day: Literal["Mon", "Tue", "Wed", "Thu", "Fri"]
    start_mins: int
    end_mins: int
    can_drive: bool = True


class TravelTime(BaseModel):
    from_location: str
    to_location: str
    mode: Literal["cta", "car", "walk"]
    minutes: int


class Conflict(BaseModel):
    conflict_id: str
    rule_name: Literal[
        "TRANSPORT_CONFLICT",
        "SUPERVISION_GAP",
        "OVERLOADED_DAY",
        "RECURRING_BOTTLENECK",
    ]
    rule_code: str
    day: Literal["Mon", "Tue", "Wed", "Thu", "Fri"]
    start_mins: int
    end_mins: int
    severity: Literal["CRITICAL", "HIGH", "MEDIUM"]
    people_involved: list[str]
    events_involved: list[str]
    evidence: str
