from ai_engine.rag.retriever import RAGRetriever


def main():

    retriever = RAGRetriever()

    test_queries = [
        "Database connection timeout and PostgreSQL failure",
        "The application cannot connect because all database connections are occupied",
        "Users are experiencing slow API responses",
        "The server is running out of memory"
    ]

    print("\n========== SENTINELAI SEMANTIC RAG TEST ==========")

    for query in test_queries:

        print("\nQuery:", query)

        results = retriever.retrieve(query, top_k=3)

        for index, result in enumerate(results, start=1):

            print(
                f"{index}. {result['category']} "
                f"| Similarity: {result['relevance_score']}%"
            )

    print("\n========== ALL TESTS COMPLETED ==========")


if __name__ == "__main__":
    main()