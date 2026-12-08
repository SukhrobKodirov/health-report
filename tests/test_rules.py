import pytest

from healthreport.rules import Level, evaluate

DISK = {"direction": "above", "warning": 80, "critical": 90}
MEMORY = {"direction": "below", "warning": 20, "critical": 10}

@pytest.mark.parametrize(
    "value, expected",
    [
        (61, Level.OK),
        (80, Level.WARNING),
        (89, Level.WARNING),
        (90, Level.CRITICAL),
    ],
)

def test_above(value, expected):
    assert evaluate(value, DISK) == expected

@pytest.mark.parametrize(
    "value, expected",
    [
        (41, Level.OK),
        (20, Level.WARNING),
        (11, Level.WARNING),
        (10, Level.CRITICAL),
    ],
)

def test_below(value, expected):
    assert evaluate(value, MEMORY) == expected