
from types import SimpleNamespace

import pytest

from ai_engine.correlation.correlator import IncidentCorrelationEngine


@pytest.fixture
def engine():
    return IncidentCorrelationEngine()


def make_incident(
    incident_id=1,
    title="Database Connection Failure",
    description="PostgreSQL database connection timeout",
    service_name="database-service",
    category="DATABASE",
    severity="HIGH",
    status="open",
):
    return SimpleNamespace(
        id=incident_id,
        title=title,
        description=description,
        service_name=service_name,
        category=category,
        severity=severity,
        status=status,
    )


def test_tokenize_removes_stop_words(engine):
    result = engine._tokenize(
        "The database service has a connection failure"
    )

    assert result == {"database", "connection"}


def test_tokenize_handles_uppercase_and_punctuation(engine):
    result = engine._tokenize(
        "DATABASE!!! Connection, TIMEOUT."
    )

    assert result == {"database", "connection", "timeout"}


def test_tokenize_handles_empty_input(engine):
    assert engine._tokenize("") == set()
    assert engine._tokenize(None) == set()


def test_identical_incidents_have_maximum_similarity(engine):
    incident = make_incident()
    candidate = make_incident(incident_id=2)

    result = engine._calculate_similarity(
        incident, candidate
    )

    assert result["similarity_score"] == 100.0
    assert result["text_similarity"] == 100.0
    assert result["service_match"] is True
    assert result["category_match"] is True


def test_service_match_adds_30_points(engine):
    incident = make_incident(
        service_name="payment-service",
        category="DATABASE",
        title="Database failure",
        description="Connection timeout",
    )

    candidate = make_incident(
        incident_id=2,
        service_name="payment-service",
        category="NETWORK",
        title="Unknown event",
        description="No matching keywords",
    )

    result = engine._calculate_similarity(
        incident, candidate
    )

    assert result["service_match"] is True
    assert result["category_match"] is False
    assert result["similarity_score"] == 30.0


def test_category_match_adds_20_points(engine):
    incident = make_incident(
        category="DATABASE",
        service_name="service-one",
        title="Database failure",
        description="Connection timeout",
    )

    candidate = make_incident(
        incident_id=2,
        category="DATABASE",
        service_name="service-two",
        title="Unknown event",
        description="No matching keywords",
    )

    result = engine._calculate_similarity(
        incident, candidate
    )

    assert result["category_match"] is True
    assert result["service_match"] is False
    assert result["similarity_score"] == 20.0


def test_service_and_category_match_reach_50_points(engine):
    incident = make_incident(
        service_name="database-service",
        category="DATABASE",
        title="Database failure",
        description="Connection timeout",
    )

    candidate = make_incident(
        incident_id=2,
        service_name="database-service",
        category="DATABASE",
        title="Unknown event",
        description="No matching keywords",
    )

    result = engine._calculate_similarity(
        incident, candidate
    )

    assert result["similarity_score"] == 50.0


def test_service_matching_is_case_insensitive(engine):
    incident = make_incident(
        service_name="Database-Service"
    )

    candidate = make_incident(
        incident_id=2,
        service_name="database-service"
    )

    result = engine._calculate_similarity(
        incident, candidate
    )

    assert result["service_match"] is True


def test_category_matching_is_case_insensitive(engine):
    incident = make_incident(category="database")
    candidate = make_incident(
        incident_id=2,
        category="DATABASE"
    )

    result = engine._calculate_similarity(
        incident, candidate
    )

    assert result["category_match"] is True


def test_empty_text_does_not_cause_error(engine):
    incident = make_incident(
        title=None,
        description=None,
        service_name=None,
        category=None,
    )

    candidate = make_incident(
        incident_id=2,
        title=None,
        description=None,
        service_name=None,
        category=None,
    )

    result = engine._calculate_similarity(
        incident, candidate
    )

    assert result["similarity_score"] == 0.0
    assert result["text_similarity"] == 0.0
    assert result["common_keywords"] == []


def test_find_related_incidents_excludes_same_incident(engine):
    incident = make_incident()
    candidate = make_incident(incident_id=2)

    result = engine.find_related_incidents(
        incident, [incident, candidate]
    )

    assert result["related_incident_count"] == 1
    assert result["related_incidents"][0]["incident_id"] == 2


def test_find_related_incidents_respects_threshold(engine):
    incident = make_incident(
        service_name="service-one",
        category="DATABASE",
        title="Database failure",
        description="Connection timeout",
    )

    candidate = make_incident(
        incident_id=2,
        service_name="service-two",
        category="NETWORK",
        title="Unrelated event",
        description="No matching keywords",
    )

    result = engine.find_related_incidents(
        incident, [candidate]
    )

    assert result["related_incident_count"] == 0
    assert result["related_incidents"] == []


def test_related_incidents_are_sorted_by_score(engine):
    incident = make_incident()

    low_match = make_incident(
        incident_id=2,
        title="Database timeout",
        description="Unrelated issue",
        service_name="other-service",
        category="NETWORK",
    )

    high_match = make_incident(
        incident_id=3,
        title="Database Connection Failure",
        description="PostgreSQL database connection timeout",
        service_name="database-service",
        category="DATABASE",
    )

    result = engine.find_related_incidents(
        incident, [low_match, high_match]
    )

    scores = [
        item["similarity_score"]
        for item in result["related_incidents"]
    ]

    assert scores == sorted(scores, reverse=True)
    assert result["related_incidents"][0]["incident_id"] == 3


def test_result_contains_expected_fields(engine):
    incident = make_incident()
    candidate = make_incident(incident_id=2)

    result = engine.find_related_incidents(
        incident, [candidate]
    )

    assert result["incident_id"] == 1
    assert result["related_incident_count"] == 1
    assert result["similarity_threshold"] == 35.0
    assert result["analysis_type"] == (
        "weighted_rule_based_similarity"
    )

    related = result["related_incidents"][0]

    expected_fields = {
        "incident_id",
        "title",
        "service_name",
        "category",
        "severity",
        "status",
        "similarity_score",
        "text_similarity",
        "service_match",
        "category_match",
        "common_keywords",
    }

    assert expected_fields.issubset(related.keys())
