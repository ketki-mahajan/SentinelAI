
from types import SimpleNamespace

import pytest

from ai_engine.agents.incident_agent import IncidentOrchestrationAgent


class FakeClassifier:

    def classify(self, title, description):
        return {
            "category": "DATABASE",
            "confidence": "HIGH",
            "scores": {"DATABASE": 10},
        }


class FakePriorityScorer:

    def calculate_priority(self, severity, category, confidence):
        return {
            "priority": "P1",
            "priority_score": 85,
            "severity": severity,
            "category": category,
            "confidence": confidence,
        }


class FakeRootCauseAnalyzer:

    def analyze(self, incident, related_logs):
        return {
            "root_cause": "Database connection pool exhaustion",
            "recommendation": "Inspect connection pool usage",
            "analysis_type": "rule_based",
            "confidence": "HIGH",
            "category": "DATABASE",
            "evidence": ["Database connection timeout"],
            "evidence_details": [],
            "matching_log_count": len(related_logs),
            "related_log_count": len(related_logs),
            "category_scores": {"DATABASE": 10},
        }


class FakeCorrelationEngine:

    def find_related_incidents(self, incident, all_incidents):
        return {
            "incident_id": incident.id,
            "related_incident_count": 1,
            "related_incidents": [],
            "similarity_threshold": 35.0,
            "analysis_type": "weighted_rule_based_similarity",
        }


class FakeRecommendationEngine:

    def generate_recommendations(
        self, category, severity, priority, root_cause=None
    ):
        return {
            "category": category,
            "severity": severity,
            "priority": priority,
            "urgency": "URGENT",
            "root_cause": root_cause,
            "immediate_actions": ["Inspect database connections"],
            "preventive_actions": ["Configure database monitoring"],
            "verification_steps": ["Verify database connectivity"],
            "analysis_type": "rule_based_recommendation",
        }


class FakeRAGRetriever:

    def __init__(self):
        self.last_query = None
        self.last_top_k = None

    def retrieve(self, query, top_k=3):
        self.last_query = query
        self.last_top_k = top_k

        return [
            {
                "category": "DATABASE",
                "problem": "Database connection failure",
                "root_cause": "Connection pool exhaustion",
                "solution": ["Inspect connection pool"],
                "relevance_score": 95.0,
                "matched_keywords": [],
            }
        ]


class FakeOllamaClient:

    def __init__(self, should_fail=False):
        self.should_fail = should_fail
        self.last_prompt = None
        self.last_system = None
        self.last_temperature = None

    def generate(self, prompt, system, temperature):
        self.last_prompt = prompt
        self.last_system = system
        self.last_temperature = temperature

        if self.should_fail:
            raise RuntimeError("Ollama is unavailable")

        return {
            "model": "llama3.2:3b",
            "response": "Database connection pool requires investigation.",
        }


@pytest.fixture
def agent(monkeypatch):

    monkeypatch.setattr(
        "ai_engine.agents.incident_agent.IncidentClassifier",
        FakeClassifier,
    )

    monkeypatch.setattr(
        "ai_engine.agents.incident_agent.IncidentPriorityScorer",
        FakePriorityScorer,
    )

    monkeypatch.setattr(
        "ai_engine.agents.incident_agent.RootCauseAnalyzer",
        FakeRootCauseAnalyzer,
    )

    monkeypatch.setattr(
        "ai_engine.agents.incident_agent.IncidentCorrelationEngine",
        FakeCorrelationEngine,
    )

    monkeypatch.setattr(
        "ai_engine.agents.incident_agent.IncidentRecommendationEngine",
        FakeRecommendationEngine,
    )

    monkeypatch.setattr(
        "ai_engine.agents.incident_agent.RAGRetriever",
        FakeRAGRetriever,
    )

    monkeypatch.setattr(
        "ai_engine.agents.incident_agent.OllamaClient",
        FakeOllamaClient,
    )

    return IncidentOrchestrationAgent()


@pytest.fixture
def incident():

    return SimpleNamespace(
        id=101,
        title="Database Connection Failure",
        description="PostgreSQL connection timeout",
        severity="CRITICAL",
        service_name="database-service",
        category="DATABASE",
        status="open",
    )


@pytest.fixture
def logs():

    return [
        SimpleNamespace(
            id=501,
            level="ERROR",
            service_name="database-service",
            message="Database connection timeout",
            timestamp="2026-12-24 09:00:00",
        )
    ]


def test_agent_initializes_all_components(agent):

    assert isinstance(agent.classifier, FakeClassifier)
    assert isinstance(agent.priority_scorer, FakePriorityScorer)
    assert isinstance(agent.root_cause_analyzer, FakeRootCauseAnalyzer)
    assert isinstance(agent.correlation_engine, FakeCorrelationEngine)
    assert isinstance(agent.recommendation_engine, FakeRecommendationEngine)
    assert isinstance(agent.rag_retriever, FakeRAGRetriever)
    assert isinstance(agent.llm_client, FakeOllamaClient)


def test_get_value_supports_dictionary():

    result = IncidentOrchestrationAgent._get_value(
        {"title": "Database failure"}, "title"
    )

    assert result == "Database failure"


def test_get_value_supports_object(incident):

    result = IncidentOrchestrationAgent._get_value(
        incident, "title"
    )

    assert result == "Database Connection Failure"


def test_get_value_returns_default():

    result = IncidentOrchestrationAgent._get_value(
        {}, "missing", "default"
    )

    assert result == "default"


def test_process_incident_completes_workflow(agent, incident, logs):

    result = agent.process_incident(
        incident, logs, [incident]
    )

    assert result["workflow_status"] == "completed"
    assert result["agent"] == "IncidentOrchestrationAgent"
    assert result["incident_id"] == 101


def test_process_incident_returns_classification(agent, incident, logs):

    result = agent.process_incident(
        incident, logs, [incident]
    )

    assert result["classification"]["category"] == "DATABASE"
    assert result["classification"]["confidence"] == "HIGH"


def test_process_incident_returns_priority(agent, incident, logs):

    result = agent.process_incident(
        incident, logs, [incident]
    )

    assert result["priority_analysis"]["priority"] == "P1"
    assert result["priority_analysis"]["priority_score"] == 85


def test_process_incident_returns_root_cause(agent, incident, logs):

    result = agent.process_incident(
        incident, logs, [incident]
    )

    assert (
        result["root_cause_analysis"]["root_cause"]
        == "Database connection pool exhaustion"
    )


def test_process_incident_returns_rag_results(agent, incident, logs):

    result = agent.process_incident(
        incident, logs, [incident]
    )

    assert result["rag_analysis"]["retrieval_status"] == "completed"
    assert result["rag_analysis"]["retrieved_count"] == 1
    assert len(result["rag_analysis"]["knowledge"]) == 1


def test_process_incident_returns_correlation(agent, incident, logs):

    result = agent.process_incident(
        incident, logs, [incident]
    )

    assert result["correlation"]["related_incident_count"] == 1


def test_process_incident_returns_recommendations(agent, incident, logs):

    result = agent.process_incident(
        incident, logs, [incident]
    )

    assert result["recommendations"]["urgency"] == "URGENT"
    assert len(result["recommendations"]["immediate_actions"]) > 0


def test_llm_success_returns_completed_status(agent, incident, logs):

    result = agent.process_incident(
        incident, logs, [incident]
    )

    assert result["llm_analysis"]["status"] == "completed"
    assert result["llm_analysis"]["model"] == "llama3.2:3b"
    assert result["llm_analysis"]["response"] is not None


def test_llm_failure_does_not_fail_workflow(agent, incident, logs):

    agent.llm_client.should_fail = True

    result = agent.process_incident(
        incident, logs, [incident]
    )

    assert result["workflow_status"] == "completed"
    assert result["llm_analysis"]["status"] == "unavailable"
    assert result["llm_analysis"]["response"] is None
    assert "Ollama is unavailable" in result["llm_analysis"]["error"]


def test_llm_analysis_is_added_to_root_cause(agent, incident, logs):

    result = agent.process_incident(
        incident, logs, [incident]
    )

    assert "llm_analysis" in result["root_cause_analysis"]
    assert result["root_cause_analysis"]["llm_analysis"]["status"] == "completed"


def test_rag_receives_incident_context(agent, incident, logs):

    agent.process_incident(incident, logs, [incident])

    query = agent.rag_retriever.last_query

    assert "Database Connection Failure" in query
    assert "PostgreSQL connection timeout" in query
    assert "DATABASE" in query
    assert agent.rag_retriever.last_top_k == 3


def test_llm_prompt_uses_actual_log_ids(agent, incident, logs):

    result = agent.process_incident(
        incident, logs, [incident]
    )

    prompt = agent.llm_client.last_prompt

    assert "501" in prompt
    assert "Database connection timeout" in prompt
    assert result["llm_analysis"]["status"] == "completed"


def test_llm_uses_expected_temperature(agent, incident, logs):

    agent.process_incident(incident, logs, [incident])

    assert agent.llm_client.last_temperature == 0.1


def test_prompt_supports_dictionary_incident(agent):

    incident_data = {
        "id": 202,
        "title": "Payment failure",
        "description": "Transaction timeout",
        "severity": "HIGH",
        "service_name": "payment-service",
    }

    classification = {
        "category": "PAYMENT",
        "confidence": "HIGH",
    }

    priority = {
        "priority": "P2",
        "priority_score": 60,
    }

    root_cause = {
        "root_cause": "Gateway timeout",
        "category": "PAYMENT",
    }

    prompt = agent._build_llm_prompt(
        incident_data,
        [],
        classification,
        priority,
        root_cause,
        [],
    )

    assert "Payment failure" in prompt
    assert "payment-service" in prompt
    assert "Gateway timeout" in prompt


def test_workflow_failure_returns_failed_status(agent, incident, logs):

    def fail_classification(title, description):
        raise RuntimeError("Classification failed")

    agent.classifier.classify = fail_classification

    result = agent.process_incident(
        incident, logs, [incident]
    )

    assert result["workflow_status"] == "failed"
    assert result["incident_id"] == 101
    assert "Classification failed" in result["error"]


def test_workflow_failure_preserves_agent_name(agent, incident, logs):

    agent.classifier.classify = lambda title, description: (
        1 / 0
    )

    result = agent.process_incident(
        incident, logs, [incident]
    )

    assert result["agent"] == "IncidentOrchestrationAgent"
    assert result["workflow_status"] == "failed"


def test_prompt_limits_logs_to_fifteen(agent):

    many_logs = [
        {
            "id": index,
            "level": "ERROR",
            "service_name": "database-service",
            "message": f"Database error {index}",
            "timestamp": "",
        }
        for index in range(20)
    ]

    prompt = agent._build_llm_prompt(
        {"id": 1, "title": "Database failure"},
        many_logs,
        {"category": "DATABASE", "confidence": "HIGH"},
        {"priority": "P1", "priority_score": 85},
        {"root_cause": "Unknown", "category": "DATABASE"},
        [],
    )

    assert "Database error 14" in prompt
    assert "Database error 15" not in prompt


def test_prompt_limits_knowledge_to_three_items(agent):

    knowledge = [
        {
            "category": "DATABASE",
            "problem": f"Problem {index}",
            "root_cause": "Unknown",
            "relevance_score": 90,
        }
        for index in range(5)
    ]

    prompt = agent._build_llm_prompt(
        {"id": 1, "title": "Database failure"},
        [],
        {"category": "DATABASE", "confidence": "HIGH"},
        {"priority": "P1", "priority_score": 85},
        {"root_cause": "Unknown", "category": "DATABASE"},
        knowledge,
    )

    assert "Problem 2" in prompt
    assert "Problem 3" not in prompt
