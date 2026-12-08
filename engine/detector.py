from collections import Counter
from engine.schema import Conflict, Event, Person, TravelTime

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri"]


def fmt_time(mins: int) -> str:
    return f"{mins // 60:02d}:{mins % 60:02d}"


def get_travel_mins(
    travel_times: list[TravelTime], loc_a: str, loc_b: str, default: int = 25
) -> int:
    if loc_a == loc_b:
        return 0
    for tt in travel_times:
        if (tt.from_location == loc_a and tt.to_location == loc_b) or (
            tt.from_location == loc_b and tt.to_location == loc_a
        ):
            return tt.minutes
    return default


def detect_conflicts(
    people: list[Person],
    events: list[Event],
    travel_times: list[TravelTime],
    historical_collisions: list[tuple[str, int]] | None = None,
) -> list[Conflict]:
    conflicts: list[Conflict] = []
    caregivers = [p for p in people if p.role == "caregiver"]
    children = [p for p in people if p.role == "child"]

    for day in DAYS:
        day_events = [e for e in events if e.day == day]
        cg_events = [e for e in day_events if any(c.person_id == e.person_id for c in caregivers)]

        # Rule 1: SUPERVISION_GAP
        for child in children:
            if child.age >= child.min_supervision_age:
                continue
            c_evs = sorted(
                [e for e in day_events if e.person_id == child.person_id],
                key=lambda x: x.start_mins,
            )
            for idx, ev in enumerate(c_evs):
                if not ev.needs_adult:
                    continue
                window_start = ev.end_mins
                window_end = c_evs[idx + 1].start_mins if idx + 1 < len(c_evs) else max(window_start + 90, 17 * 60 + 30)
                uncovered_start = None
                uncovered_end = None
                for t in range(window_start, window_end, 15):
                    adult_free = any(
                        not any(
                            ce.person_id == cg.person_id and ce.start_mins <= t < ce.end_mins
                            for ce in cg_events
                        )
                        for cg in caregivers
                    )
                    if not adult_free:
                        if uncovered_start is None:
                            uncovered_start = t
                        uncovered_end = t + 15
                if uncovered_start is not None and (uncovered_end - uncovered_start) >= 15:
                    conflicts.append(
                        Conflict(
                            conflict_id=f"sup_{day}_{child.person_id}_{uncovered_start}",
                            rule_name="SUPERVISION_GAP",
                            rule_code="RULE-02:MIN_SUPERVISION_WINDOW",
                            day=day,
                            start_mins=uncovered_start,
                            end_mins=uncovered_end,
                            severity="CRITICAL" if (uncovered_end - uncovered_start) >= 60 else "HIGH",
                            people_involved=[child.first_name] + [c.first_name for c in caregivers],
                            events_involved=[ev.title],
                            evidence=(
                                f"{child.first_name} (age {child.age}) finishes {ev.title} at "
                                f"{fmt_time(ev.end_mins)} with no caregiver available until {fmt_time(uncovered_end)}."
                            ),
                        )
                    )

        # Rule 2: TRANSPORT_CONFLICT
        pickups = sorted(
            [e for e in day_events if any(c.person_id == e.person_id for c in children) and e.needs_adult],
            key=lambda x: x.end_mins,
        )
        if len(caregivers) == 1:
            cg = caregivers[0]
            for i in range(len(pickups)):
                for j in range(i + 1, len(pickups)):
                    a, b = pickups[i], pickups[j]
                    req = get_travel_mins(travel_times, a.location_id, b.location_id)
                    slack = abs(b.end_mins - a.end_mins)
                    if slack < req:
                        conflicts.append(
                            Conflict(
                                conflict_id=f"tr_{day}_{a.event_id}_{b.event_id}",
                                rule_name="TRANSPORT_CONFLICT",
                                rule_code="RULE-01:SINGLE_AGENT_TRANSIT_SLACK",
                                day=day,
                                start_mins=min(a.end_mins, b.end_mins),
                                end_mins=max(a.end_mins, b.end_mins) + req,
                                severity="CRITICAL",
                                people_involved=[cg.first_name, a.person_id, b.person_id],
                                events_involved=[a.title, b.title],
                                evidence=(
                                    f"{cg.first_name} needs {req}m transit between {a.location_id} "
                                    f"({fmt_time(a.end_mins)}) and {b.location_id} ({fmt_time(b.end_mins)}), "
                                    f"but only {slack}m exists."
                                ),
                            )
                        )

        # Rule 3: OVERLOADED_DAY
        if len(day_events) >= 5:
            conflicts.append(
                Conflict(
                    conflict_id=f"ov_{day}",
                    rule_name="OVERLOADED_DAY",
                    rule_code="RULE-03:TRANSITION_DENSITY_THRESHOLD",
                    day=day,
                    start_mins=14 * 60 + 30,
                    end_mins=18 * 60,
                    severity="MEDIUM",
                    people_involved=[p.first_name for p in people],
                    events_involved=[e.title for e in day_events],
                    evidence=f"{day} has {len(day_events)} household transitions exceeding threshold of 4.",
                )
            )

    # Rule 4: RECURRING_BOTTLENECK
    if historical_collisions:
        counts = Counter(historical_collisions)
        for (day, hour), freq in counts.items():
            if freq >= 3:
                conflicts.append(
                    Conflict(
                        conflict_id=f"rec_{day}_{hour}",
                        rule_name="RECURRING_BOTTLENECK",
                        rule_code="RULE-04:HORIZON_FREQUENCY_PATTERN",
                        day=day,
                        start_mins=hour * 60,
                        end_mins=(hour + 1) * 60,
                        severity="HIGH",
                        people_involved=[p.first_name for p in people],
                        events_involved=["Recurring Afternoon Window"],
                        evidence=f"Collision on {day} at {hour:02d}:00 occurred in {freq} of 4 weeks.",
                    )
                )

    return conflicts
