import numpy as np
from sentence_transformers import SentenceTransformer

from ai_engine.rag.knowledge_base import IncidentKnowledgeBase


class RAGRetriever:

    def __init__(self):

        self.knowledge_base = IncidentKnowledgeBase()

        self.model = None
        self.knowledge = self.knowledge_base.get_knowledge()
        self.knowledge_embeddings = None

    def load_model(self):

        if self.model is None:

            self.model = SentenceTransformer(
                "sentence-transformers/all-MiniLM-L6-v2"
            )

        return self.model

    def prepare_knowledge_embeddings(self):

        if self.knowledge_embeddings is not None:
            return

        model = self.load_model()

        documents = []

        for item in self.knowledge:

            document = " ".join([
                item["category"],
                item["problem"],
                item["root_cause"],
                " ".join(item["keywords"]),
                " ".join(item["solution"])
            ])

            documents.append(document)

        self.knowledge_embeddings = model.encode(
            documents,
            normalize_embeddings=True
        )

    def retrieve(self, query, top_k=3):

        if not query or not query.strip():
            return []

        self.prepare_knowledge_embeddings()

        model = self.load_model()

        query_embedding = model.encode(
            [query],
            normalize_embeddings=True
        )[0]

        similarities = np.dot(
            self.knowledge_embeddings,
            query_embedding
        )

        ranked_indices = np.argsort(similarities)[::-1]

        results = []

        for index in ranked_indices[:max(1, top_k)]:

            item = self.knowledge[index]
            similarity = float(similarities[index])

            results.append({
                "category": item["category"],
                "problem": item["problem"],
                "root_cause": item["root_cause"],
                "solution": item["solution"],
                "relevance_score": round(similarity * 100, 2),
                "matched_keywords": []
            })

        return results