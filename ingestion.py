
from pathlib import Path

import psycopg
from pgvector.psycopg import register_vector
from sentence_transformers import SentenceTransformer


# Configuration
CHUNKS_PATH = Path("outputs/chunks.txt")

from pipeline.db_config import DB_CONFIG

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def load_chunks():
    """Read generated chunks from the text file."""

    content = CHUNKS_PATH.read_text(encoding="utf-8")

    chunks = []

    for section in content.split("--- CHUNK"):
        if "---" not in section:
            continue

        chunk_text = section.split("---", 1)[1].strip()

        if chunk_text:
            chunks.append(chunk_text)

    return chunks


def main():
    print("Loading PDF chunks...")

    chunks = load_chunks()
    print(f"Total chunks loaded: {len(chunks)}")

    if not chunks:
        print("No chunks found. Run main.py first.")
        return

    print("\nLoading embedding model...")
    model = SentenceTransformer(MODEL_NAME)

    print("\nGenerating embeddings...")
    embeddings = model.encode(
        chunks,
        normalize_embeddings=True
    )

    print(f"Generated embeddings: {len(embeddings)}")
    print(f"Embedding dimensions: {embeddings.shape[1]}")

    print("\nConnecting to PostgreSQL...")

    with psycopg.connect(**DB_CONFIG) as connection:
        register_vector(connection)

        with connection.cursor() as cursor:
            cursor.execute(
                "TRUNCATE TABLE pdf_chunks RESTART IDENTITY"
            )

            for chunk, embedding in zip(chunks, embeddings):
                cursor.execute(
                    """
                    INSERT INTO pdf_chunks (content, embedding)
                    VALUES (%s, %s)
                    """,
                    (chunk, embedding)
                )

        connection.commit()

    print("\nEmbeddings stored successfully!")

    with psycopg.connect(**DB_CONFIG) as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM pdf_chunks")
            total = cursor.fetchone()[0]

    print(f"Total records stored in PostgreSQL: {total}")


if __name__ == "__main__":
    main()
