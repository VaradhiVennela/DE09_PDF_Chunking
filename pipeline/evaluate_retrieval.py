
import json
from pathlib import Path

import psycopg
from sentence_transformers import SentenceTransformer


# Project configuration
BASE_DIR = Path(__file__).resolve().parent.parent
QUERY_FILE = BASE_DIR / "evaluation" / "queries.json"
RESULT_FILE = BASE_DIR / "evaluation" / "results.json"

from db_config import DB_CONFIG

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
TOP_K = 3


def load_queries():
    """Load the retrieval evaluation questions."""
    with open(QUERY_FILE, "r", encoding="utf-8") as file:
        queries = json.load(file)

    if len(queries) != 10:
        raise ValueError(
            f"Expected 10 test queries, found {len(queries)}"
        )

    return queries


def retrieve_documents(cursor, embedding):
    """Retrieve the top matching chunks from pgvector."""

    vector_string = "[" + ",".join(
        str(float(value)) for value in embedding
    ) + "]"

    cursor.execute(
        """
        SELECT
            metadata->>'source' AS source,
            content,
            1 - (embedding <=> %s::vector) AS similarity
        FROM pdf_chunks
        WHERE document_hash IS NOT NULL
          AND embedding IS NOT NULL
        ORDER BY embedding <=> %s::vector
        LIMIT %s;
        """,
        (vector_string, vector_string, TOP_K)
    )

    return cursor.fetchall()


def evaluate_retrieval():
    """Evaluate retrieval accuracy using the 10 test queries."""

    print("Loading evaluation queries...")
    queries = load_queries()

    print("Loading embedding model...")
    model = SentenceTransformer(MODEL_NAME)

    print("Connecting to PostgreSQL...")
    connection = psycopg.connect(**DB_CONFIG)

    results = []
    hits = 0

    try:
        with connection.cursor() as cursor:

            for index, item in enumerate(queries, start=1):
                question = item["query"]
                expected_source = item["expected_source"]

                embedding = model.encode(
                    question,
                    normalize_embeddings=True
                )

                retrieved = retrieve_documents(cursor, embedding)

                retrieved_sources = [
                    row[0] for row in retrieved if row[0]
                ]

                hit = expected_source in retrieved_sources

                if hit:
                    hits += 1

                result = {
                    "query_number": index,
                    "query": question,
                    "expected_source": expected_source,
                    "retrieved_sources": retrieved_sources,
                    "hit": hit
                }

                results.append(result)

                status = "HIT" if hit else "MISS"

                print(
                    f"{index:02d}. {status} | "
                    f"Expected: {expected_source} | "
                    f"Retrieved: {retrieved_sources}"
                )

    finally:
        connection.close()

    total = len(queries)
    hit_rate = (hits / total) * 100

    summary = {
        "total_queries": total,
        "successful_hits": hits,
        "misses": total - hits,
        "top_k": TOP_K,
        "hit_rate_percent": round(hit_rate, 2),
        "results": results
    }

    with open(RESULT_FILE, "w", encoding="utf-8") as file:
        json.dump(summary, file, indent=4)

    print("\n========== RETRIEVAL EVALUATION ==========")
    print(f"Total queries : {total}")
    print(f"Successful hits: {hits}")
    print(f"Misses         : {total - hits}")
    print(f"Hit rate       : {hit_rate:.2f}%")
    print(f"Results saved  : {RESULT_FILE}")


if __name__ == "__main__":
    evaluate_retrieval()
