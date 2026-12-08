from engine.schema import Conflict, Event, Person, TravelTime
from engine.detector import detect_conflicts
from solver.cpsat_solver import solve_pickup_assignment


def test_deterministic_transport_and_supervision_detection():
    people = [
        Person(person_id="maya", first_name="Maya", role="caregiver", age=36),
        Person(person_id="leo", first_name="Leo", role="child", age=8, min_supervision_age=11),
        Person(person_id="nia", first_name="Nia", role="child", age=11, min_supervision_age=11),
    ]
    events = [
        Event(event_id="e1", person_id="maya", day="Mon", title="Work", location_id="Loop", start_mins=540, end_mins=990, needs_adult=False, category="work"),
        Event(event_id="e2", person_id="leo", day="Mon", title="CPS Elem", location_id="Bronzeville", start_mins=465, end_mins=885, needs_adult=True, category="school"),
        Event(event_id="e3", person_id="nia", day="Mon", title="CPS Mid", location_id="Bridgeport", start_mins=510, end_mins=930, needs_adult=True, category="school"),
    ]
    travel = [TravelTime(from_location="Bronzeville", to_location="Bridgeport", mode="cta", minutes=50)]
    conflicts = detect_conflicts(people, events, travel)
    rules = {c.rule_name for c in conflicts}
    assert "SUPERVISION_GAP" in rules
    assert "TRANSPORT_CONFLICT" in rules


def test_zero_false_positives_on_clean_week():
    people = [
        Person(person_id="mom", first_name="Elena", role="caregiver", age=38),
        Person(person_id="kid", first_name="Sofia", role="child", age=9, min_supervision_age=11),
    ]
    events = [
        Event(event_id="e1", person_id="mom", day="Mon", title="Shift", location_id="Home", start_mins=540, end_mins=840, needs_adult=False, category="work"),
        Event(event_id="e2", person_id="kid", day="Mon", title="School", location_id="Local", start_mins=480, end_mins=900, needs_adult=True, category="school"),
    ]
    conflicts = detect_conflicts(people, events, [])
    assert len(conflicts) == 0


def test_cpsat_solver_relaxation():
    res_no_backup = solve_pickup_assignment(2, [(840, 1080)], [885, 895], allow_backup=False)
    assert res_no_backup["feasible"] is False

    res_with_backup = solve_pickup_assignment(2, [(840, 1080)], [885, 895], allow_backup=True)
    assert res_with_backup["feasible"] is True
