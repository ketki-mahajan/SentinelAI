
import numpy as np
import pytest

from ai_engine.rag.retriever import RAGRetriever


SAMPLE_KNOWLEDGE = [
    {
        "category": "DATABASE",
        "problem": "Database connection failure",
        "root_cause": "Connection pool exhaustion",
        "keywords": ["database", "connection", "pool"],
        "solution": ["Check connections", "Increase pool limits"],
    },
    {
        "category": "NETWORK",
        "problem": "Network connectivity failure",
        "root_cause": "Network interruption",
        "keywords": ["network", "connectivity"],
        "solution": ["Check network connectivity"],
    },
    {
        "category": "PAYMENT",
        "problem": "Payment gateway failure",
        "root_cause": "Gateway timeout",
        "keywords": ["payment", "gateway"],
        "solution": ["Check payment gateway"],
    },
]


class FakeKnowledgeBase:

    def get_knowledge(self):
        return SAMPLE_KNOWLEDGE


class FakeSentenceTransformer:

    def __init__(self, model_name):
        self.model_name = model_name
        self.encode_calls = []

    def encode(self, texts, normalize_embeddings=True):
        self.encode_calls.append(texts)

        if len(texts) == 3:
            return np.array([
                [1.0, 0.0],
                [0.0, 1.0],
                [0.7, 0.7],
            ])

        return np.array([[1.0, 0.0]]) if len(texts) == 1 else np.array([])


@pytest.fixture
def retriever(monkeypatch):

    monkeypatch.setattr(
        "ai_engine.rag.retriever.IncidentKnowledgeBase",
        FakeKnowledgeBase,
    )

    monkeypatch.setattr(
        "ai_engine.rag.retriever.SentenceTransformer",
        FakeSentenceTransformer,
    )

    return RAGRetriever()


def test_retriever_initializes_knowledge(retriever):

    assert len(retriever.knowledge) == 3
    assert retriever.model is None
    assert retriever.knowledge_embeddings is None


def test_load_model_creates_sentence_transformer(retriever):

    model = retriever.load_model()

    assert isinstance(model, FakeSentenceTransformer)
    assert model.model_name == (
        "sentence-transformers/all-MiniLM-L6-v2"
    )


def test_load_model_reuses_existing_model(retriever):

    first_model = retriever.load_model()
    second_model = retriever.load_model()

    assert first_model is second_model


def test_prepare_knowledge_embeddings(retriever):

    retriever.prepare_knowledge_embeddings()

    assert retriever.knowledge_embeddings is not None
    assert retriever.knowledge_embeddings.shape == (3, 2)


def test_prepare_embeddings_uses_normalized_embeddings(retriever):

    retriever.prepare_knowledge_embeddings()

    assert retriever.model.encode_calls
    assert retriever.model.encode_calls[0] == [
        "DATABASE Database connection failure "
        "Connection pool exhaustion database connection pool "
        "Check connections Increase pool limits",
        "NETWORK Network connectivity failure "
        "Network interruption network connectivity "
        "Check network connectivity",
        "PAYMENT Payment gateway failure "
        "Gateway timeout payment gateway Check payment gateway",
    ]


def test_prepare_embeddings_does_not_repeat(retriever):

    retriever.prepare_knowledge_embeddings()

    first_embeddings = retriever.knowledge_embeddings
    first_call_count = len(retriever.model.encode_calls)

    retriever.prepare_knowledge_embeddings()

    assert retriever.knowledge_embeddings is first_embeddings
    assert len(retriever.model.encode_calls) == first_call_count


def test_empty_query_returns_empty_list(retriever):

    result = retriever.retrieve("")

    assert result == []
    assert retriever.model is None


def test_whitespace_query_returns_empty_list(retriever):

    result = retriever.retrieve("   ")

    assert result == []
    assert retriever.model is None


def test_retrieve_returns_ranked_results(retriever):

    result = retriever.retrieve("database connection")

    assert len(result) == 3
    assert result[0]["category"] == "DATABASE"
    assert result[1]["category"] == "PAYMENT"
    assert result[2]["category"] == "NETWORK"


def test_retrieve_respects_top_k(retriever):

    result = retriever.retrieve(
        "database connection",
        top_k=2,
    )

    assert len(result) == 2


def test_retrieve_returns_at_least_one_result(retriever):

    result = retriever.retrieve(
        "database connection",
        top_k=0,
    )

    assert len(result) == 1


def test_retrieve_returns_expected_fields(retriever):

    result = retriever.retrieve("database connection")

    expected_fields = {
        "category",
        "problem",
        "root_cause",
        "solution",
        "relevance_score",
        "matched_keywords",
    }

    assert expected_fields.issubset(result[0].keys())


def test_relevance_scores_are_descending(retriever):

    result = retriever.retrieve("database connection")

    scores = [
        item["relevance_score"]
        for item in result
    ]

    assert scores == sorted(scores, reverse=True)


def test_matched_keywords_is_empty_list(retriever):

    result = retriever.retrieve("database connection")

    assert result[0]["matched_keywords"] == []


def test_top_k_larger_than_knowledge_returns_all(retriever):

    result = retriever.retrieve(
        "database connection",
        top_k=10,
    )

    assert len(result) == 3
