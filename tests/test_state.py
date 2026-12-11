from healthreport.rules import Level
from healthreport.state import find_changes, load_state, save_state


def test_missing_state_file_is_empty(tmp_path):
    assert load_state(tmp_path / "nope.json") == {}


def test_save_then_load_round_trip(tmp_path):
    path = tmp_path / "state.json"
    save_state(path, {"disk_used:/": Level.WARNING})
    assert load_state(path) == {"disk_used:/": "WARNING"}


def test_first_problem_is_a_change():
    changes = find_changes({}, {"disk_used:/": Level.WARNING})
    assert changes == [("disk_used:/", "OK", Level.WARNING)]


def test_recovery_is_a_change():
    changes = find_changes({"disk_used:/": "CRITICAL"}, {"disk_used:/": Level.OK})
    assert changes == [("disk_used:/", "CRITICAL", Level.OK)]

def test_same_level_is_not_a_change():
    assert find_changes({"disk_used:/": "OK"}, {"disk_used:/": Level.OK}) == []
    