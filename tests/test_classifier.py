
import pytest

from ai_engine.classification.classifier import IncidentClassifier


@pytest.fixture
def classifier():
    return IncidentClassifier()


def test_database_incident_classification(classifier):
    result = classifier.classify(
        "Database Connection Failure",
        "PostgreSQL database connection pool failed."
    )

    assert result["category"] == "DATABASE"
    assert result["confidence"] == "HIGH"


def test_payment_incident_classification(classifier):
    result = classifier.classify(
        "Payment Processing Failure",
        "Payment gateway transaction failed."
    )

    assert result["category"] == "PAYMENT"
    assert result["confidence"] == "HIGH"


def test_network_incident_classification(classifier):
    result = classifier.classify(
        "Network Connection Failure",
        "Network connectivity unavailable."
    )

    assert result["category"] == "NETWORK"
    assert result["confidence"] == "HIGH"


def test_authentication_incident_classification(classifier):
    result = classifier.classify(
        "Authentication Failure",
        "Unauthorized access denied due to invalid password."
    )

    assert result["category"] == "AUTHENTICATION"
    assert result["confidence"] == "HIGH"


def test_api_performance_classification(classifier):
    result = classifier.classify(
        "API Latency Issue",
        "Slow API response time detected."
    )

    assert result["category"] == "API_PERFORMANCE"
    assert result["confidence"] == "HIGH"


def test_infrastructure_classification(classifier):
    result = classifier.classify(
        "Server CPU Issue",
        "High CPU and memory usage detected."
    )

    assert result["category"] == "INFRASTRUCTURE"
    assert result["confidence"] == "HIGH"


def test_unknown_incident_returns_general(classifier):
    result = classifier.classify(
        "Unexpected Event",
        "An unknown application event occurred."
    )

    assert result["category"] == "GENERAL"
    assert result["confidence"] == "LOW"


def test_payment_takes_priority_over_database_root_cause(classifier):
    result = classifier.classify(
        "Payment Failure",
        "Payment transaction failed because of database timeout."
    )

    assert result["category"] == "PAYMENT"


def test_empty_input_returns_general(classifier):
    result = classifier.classify("", "")

    assert result["category"] == "GENERAL"
    assert result["confidence"] == "LOW"


def test_classifier_returns_expected_structure(classifier):
    result = classifier.classify(
        "Database Timeout",
        "PostgreSQL query timeout."
    )

    assert set(result.keys()) == {
        "category",
        "confidence",
        "scores"
    }

    assert isinstance(result["scores"], dict)
    assert len(result["scores"]) == 6


def test_classifier_handles_none_values(classifier):
    result = classifier.classify(None, None)

    assert result["category"] == "GENERAL"
    assert result["confidence"] == "LOW"
