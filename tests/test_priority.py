
import pytest

from ai_engine.priority.scorer import IncidentPriorityScorer


@pytest.fixture
def scorer():
    return IncidentPriorityScorer()


def test_critical_database_incident_gets_p1(scorer):
    result = scorer.calculate_priority(
        "CRITICAL", "DATABASE", "HIGH"
    )

    assert result["priority"] == "P1"
    assert result["priority_score"] == 80


def test_high_payment_incident_gets_p2(scorer):
    result = scorer.calculate_priority(
        "HIGH", "PAYMENT", "HIGH"
    )

    assert result["priority"] == "P2"
    assert result["priority_score"] == 65


def test_medium_database_incident_gets_p3(scorer):
    result = scorer.calculate_priority(
        "MEDIUM", "DATABASE", "MEDIUM"
    )

    assert result["priority"] == "P3"
    assert result["priority_score"] == 45


def test_low_general_incident_gets_p4(scorer):
    result = scorer.calculate_priority(
        "LOW", "GENERAL", "LOW"
    )

    assert result["priority"] == "P4"
    assert result["priority_score"] == 15


def test_unknown_category_defaults_to_general(scorer):
    result = scorer.calculate_priority(
        "HIGH", "UNKNOWN_CATEGORY", "MEDIUM"
    )

    assert result["category"] == "GENERAL"
    assert result["priority_score"] == 45
    assert result["priority"] == "P3"


def test_lowercase_inputs_are_supported(scorer):
    result = scorer.calculate_priority(
        "critical", "database", "high"
    )

    assert result["priority"] == "P1"
    assert result["priority_score"] == 80


def test_invalid_severity_raises_error(scorer):
    with pytest.raises(ValueError, match="Invalid severity level"):
        scorer.calculate_priority(
            "URGENT", "DATABASE", "HIGH"
        )


def test_invalid_confidence_raises_error(scorer):
    with pytest.raises(ValueError, match="Invalid confidence level"):
        scorer.calculate_priority(
            "HIGH", "DATABASE", "VERY_HIGH"
        )


def test_all_valid_severity_levels(scorer):
    severity_values = {
        "CRITICAL": 50,
        "HIGH": 35,
        "MEDIUM": 20,
        "LOW": 10
    }

    for severity, expected_score in severity_values.items():
        result = scorer.calculate_priority(
            severity, "GENERAL", "LOW"
        )

        assert (
            result["priority_score"]
            == expected_score + 5
        )


def test_result_contains_expected_fields(scorer):
    result = scorer.calculate_priority(
        "CRITICAL", "PAYMENT", "HIGH"
    )

    assert set(result.keys()) == {
        "priority",
        "priority_score",
        "severity",
        "category",
        "confidence"
    }
