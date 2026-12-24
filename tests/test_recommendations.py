
import pytest

from ai_engine.recommendations.engine import IncidentRecommendationEngine


@pytest.fixture
def engine():
    return IncidentRecommendationEngine()


@pytest.mark.parametrize(
    "category",
    [
        "DATABASE",
        "PAYMENT",
        "API_PERFORMANCE",
        "AUTHENTICATION",
        "NETWORK",
        "INFRASTRUCTURE",
        "GENERAL",
    ],
)
def test_all_categories_return_recommendations(engine, category):
    result = engine.generate_recommendations(
        category, "MEDIUM", "P3"
    )

    assert result["category"] == category
    assert len(result["immediate_actions"]) > 0
    assert len(result["preventive_actions"]) > 0
    assert len(result["verification_steps"]) > 0


def test_unknown_category_falls_back_to_general(engine):
    result = engine.generate_recommendations(
        "UNKNOWN", "MEDIUM", "P3"
    )

    assert result["category"] == "GENERAL"


def test_critical_severity_sets_urgent_priority(engine):
    result = engine.generate_recommendations(
        "DATABASE", "CRITICAL", "P3"
    )

    assert result["urgency"] == "URGENT"
    assert any(
        "Escalate the incident immediately"
        in action
        for action in result["immediate_actions"]
    )


def test_p1_priority_sets_urgent_priority(engine):
    result = engine.generate_recommendations(
        "PAYMENT", "LOW", "P1"
    )

    assert result["urgency"] == "URGENT"


def test_high_severity_sets_high_urgency(engine):
    result = engine.generate_recommendations(
        "NETWORK", "HIGH", "P3"
    )

    assert result["urgency"] == "HIGH"


def test_p2_priority_sets_high_urgency(engine):
    result = engine.generate_recommendations(
        "DATABASE", "LOW", "P2"
    )

    assert result["urgency"] == "HIGH"


def test_medium_severity_sets_normal_urgency(engine):
    result = engine.generate_recommendations(
        "DATABASE", "MEDIUM", "P3"
    )

    assert result["urgency"] == "NORMAL"


def test_low_severity_sets_normal_urgency(engine):
    result = engine.generate_recommendations(
        "DATABASE", "LOW", "P4"
    )

    assert result["urgency"] == "NORMAL"


def test_invalid_severity_defaults_to_medium(engine):
    result = engine.generate_recommendations(
        "DATABASE", "INVALID", "P3"
    )

    assert result["severity"] == "MEDIUM"


def test_invalid_priority_defaults_to_p3(engine):
    result = engine.generate_recommendations(
        "DATABASE", "MEDIUM", "INVALID"
    )

    assert result["priority"] == "P3"


def test_lowercase_inputs_are_normalized(engine):
    result = engine.generate_recommendations(
        "database", "high", "p2"
    )

    assert result["category"] == "DATABASE"
    assert result["severity"] == "HIGH"
    assert result["priority"] == "P2"


def test_missing_values_use_defaults(engine):
    result = engine.generate_recommendations(
        None, None, None
    )

    assert result["category"] == "GENERAL"
    assert result["severity"] == "MEDIUM"
    assert result["priority"] == "P3"
    assert result["urgency"] == "NORMAL"


def test_missing_root_cause_uses_default_message(engine):
    result = engine.generate_recommendations(
        "DATABASE", "MEDIUM", "P3", None
    )

    assert "not yet available" in result["root_cause"]


def test_database_root_cause_adds_specific_action(engine):
    result = engine.generate_recommendations(
        "DATABASE",
        "HIGH",
        "P2",
        "Database connection pool exhaustion",
    )

    assert any(
        "connection pool usage"
        in action
        for action in result["immediate_actions"]
    )


def test_payment_root_cause_adds_specific_action(engine):
    result = engine.generate_recommendations(
        "PAYMENT",
        "HIGH",
        "P2",
        "Payment gateway failure",
    )

    assert any(
        "payment gateway responses"
        in action
        for action in result["immediate_actions"]
    )


def test_api_root_cause_adds_specific_action(engine):
    result = engine.generate_recommendations(
        "API_PERFORMANCE",
        "HIGH",
        "P2",
        "High API latency and slow response",
    )

    assert any(
        "latency patterns"
        in action
        for action in result["immediate_actions"]
    )


def test_network_root_cause_adds_specific_action(engine):
    result = engine.generate_recommendations(
        "NETWORK",
        "HIGH",
        "P2",
        "Network connectivity failure",
    )

    assert any(
        "network connectivity"
        in action
        for action in result["immediate_actions"]
    )


def test_result_has_expected_structure(engine):
    result = engine.generate_recommendations(
        "DATABASE",
        "CRITICAL",
        "P1",
        "Connection pool exhaustion",
    )

    expected_fields = {
        "category",
        "severity",
        "priority",
        "urgency",
        "root_cause",
        "immediate_actions",
        "preventive_actions",
        "verification_steps",
        "analysis_type",
    }

    assert expected_fields.issubset(result.keys())
    assert result["analysis_type"] == "rule_based_recommendation"
