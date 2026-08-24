from repodoctor.models import Finding
from repodoctor.scoring import calculate_score, grade


def test_empty_findings_are_perfect():
    assert calculate_score([]) == 100
    assert grade(100) == "A"


def test_critical_finding_reduces_score():
    finding = Finding(
        "Security", "critical", "Secret", "Secret found", "Rotate it",
        ["config.py"], 25
    )
    assert calculate_score([finding]) < 100


def test_grade_boundaries():
    assert grade(95) == "A"
    assert grade(85) == "B"
    assert grade(75) == "C"
    assert grade(65) == "D"
    assert grade(50) == "F"
