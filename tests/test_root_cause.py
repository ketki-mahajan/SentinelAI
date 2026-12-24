
from types import SimpleNamespace

import pytest

from ai_engine.root_cause.analyzer import RootCauseAnalyzer


@pytest.fixture
def analyzer():
    return RootCauseAnalyzer()


def make_incident(title="", description=""):
    return SimpleNamespace(
        title=title,
        description=description
    )


def make_logs(*messages):
    return [
        SimpleNamespace(message=message)
        for message in messages
    ]


def test_database_root_cause(analyzer):
    incident = make_incident(
        "Database Connection Failure",
        "Database timeout detected."
    )

    logs = make_logs(
        "Postgres connection timeout",
        "Database connection pool exhausted."
    )

    result = analyzer.analyze(incident, logs)

    assert result["category"] == "DATABASE"
    assert result["confidence"] == "HIGH"
    assert "database timeout" in result["evidence"]
    assert result["matching_log_count"] == 2


def test_payment_root_cause(analyzer):
    incident = make_incident(
        "Payment Failed",
        "Payment processing unavailable."
    )

    logs = make_logs(
        "Payment failed during transaction processing."
    )

    result = analyzer.analyze(incident, logs)

    assert result["category"] == "PAYMENT"
    assert result["confidence"] == "MEDIUM"
    assert result["matching_log_count"] == 1


def test_api_performance_root_cause(analyzer):
    incident = make_incident(
        "API Performance Issue",
        "High latency and slow response."
    )

    logs = make_logs(
        "API response time exceeded threshold."
    )

    result = analyzer.analyze(incident, logs)

    assert result["category"] == "API_PERFORMANCE"
    assert result["confidence"] == "MEDIUM"


def test_authentication_root_cause(analyzer):
    incident = make_incident(
        "Authentication Failed",
        "Unauthorized access denied."
    )

    logs = make_logs(
        "Authentication failed due to invalid token."
    )

    result = analyzer.analyze(incident, logs)

    assert result["category"] == "AUTHENTICATION"
    assert result["confidence"] == "MEDIUM"


def test_network_root_cause(analyzer):
    incident = make_incident(
        "Network Failure",
        "Network unavailable."
    )

    logs = make_logs(
        "Connection refused by downstream service."
    )

    result = analyzer.analyze(incident, logs)

    assert result["category"] == "NETWORK"
    assert result["confidence"] == "MEDIUM"


def test_infrastructure_root_cause(analyzer):
    incident = make_incident(
        "Infrastructure Issue",
        "High CPU usage detected."
    )

    logs = make_logs(
        "High memory utilization detected."
    )

    result = analyzer.analyze(incident, logs)

    assert result["category"] == "INFRASTRUCTURE"
    assert result["confidence"] == "MEDIUM"


def test_unknown_incident_returns_general(analyzer):
    incident = make_incident(
        "Unknown Event",
        "Unexpected application behavior."
    )

    result = analyzer.analyze(incident, [])

    assert result["category"] == "GENERAL"
    assert result["confidence"] == "LOW"
    assert result["matching_log_count"] == 0
    assert result["evidence"] == []


def test_empty_incident_and_logs(analyzer):
    incident = make_incident()

    result = analyzer.analyze(incident, [])

    assert result["category"] == "GENERAL"
    assert result["confidence"] == "LOW"
    assert result["related_log_count"] == 0


def test_evidence_details_structure(analyzer):
    incident = make_incident(
        "Database Timeout",
        "Database connection failed."
    )

    logs = make_logs(
        "Database timeout occurred."
    )

    result = analyzer.analyze(incident, logs)

    assert len(result["evidence_details"]) == 1
    assert result["evidence_details"][0]["source"] == "application_log"
    assert result["evidence_details"][0]["message"] == (
        "database timeout occurred."
    )


def test_analysis_type_is_rule_based(analyzer):
    incident = make_incident(
        "Database Timeout",
        "Database connection timeout."
    )

    result = analyzer.analyze(incident, [])

    assert result["analysis_type"] == "rule_based"


def test_result_contains_expected_fields(analyzer):
    incident = make_incident(
        "Database Timeout",
        "Postgres connection timeout."
    )

    result = analyzer.analyze(incident, [])

    expected_fields = {
        "root_cause",
        "recommendation",
        "analysis_type",
        "confidence",
        "category",
        "evidence",
        "evidence_details",
        "matching_log_count",
        "related_log_count",
        "category_scores"
    }

    assert set(result.keys()) == expected_fields


def test_none_incident_fields_are_supported(analyzer):
    incident = make_incident(None, None)

    result = analyzer.analyze(incident, [])

    assert result["category"] == "GENERAL"
    assert result["confidence"] == "LOW"


def test_none_log_message_is_supported(analyzer):
    incident = make_incident(
        "Unknown Event",
        "No known failure."
    )

    logs = make_logs(None)

    result = analyzer.analyze(incident, logs)

    assert result["category"] == "GENERAL"
    assert result["related_log_count"] == 1
