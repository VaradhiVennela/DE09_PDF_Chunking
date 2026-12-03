
import psycopg
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer


from pipeline.db_config import DB_CONFIG

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def main():
    print("Loading embedding model...")
    model = SentenceTransformer(MODEL_NAME)

    question = input("\nEnter your question about the PDF: ")

    if not question.strip():
        print("Please enter a valid question.")
        return

    # Convert the question into a 384-dimensional embedding
    question_embedding = model.encode(
        question,
        normalize_embeddings=True
    )

    print("\nSearching for relevant PDF chunks...")

    with psycopg.connect(**DB_CONFIG) as connection:
        register_vector(connection)

        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    id,
                    content,
                    1 - (embedding <=> %s) AS similarity
                FROM pdf_chunks
                ORDER BY embedding <=> %s
                LIMIT 3
                """,
                (question_embedding, question_embedding)
            )

            results = cursor.fetchall()

    if not results:
        print("No matching chunks found.")
        return

    print("\n========== SEARCH RESULTS ==========")

    for rank, (chunk_id, content, similarity) in enumerate(results, start=1):
        print(f"\nResult {rank}")
        print(f"Chunk ID: {chunk_id}")
        print(f"Similarity: {similarity:.4f}")
        print("Content:")
        print(content)
        print("-" * 50)


if __name__ == "__main__":
    main()
