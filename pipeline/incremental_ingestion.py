
import json
import re
from collections import defaultdict
from pathlib import Path

import psycopg
from pgvector.psycopg import register_vector
from psycopg.types.json import Jsonb
from sentence_transformers import SentenceTransformer


INPUT_FILE = Path("outputs/processed_chunks.json")

from db_config import DB_CONFIG

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# Safety check before embedding
PII_PATTERNS = [
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    r"\b\d{3}-\d{2}-\d{4}\b",
    r"(?<!\d)(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?)\d{3}[-.\s]?\d{4}(?!\d)",
]


def check_pii(text):
    """Reject chunks containing unredacted PII."""

    for pattern in PII_PATTERNS:
        if re.search(pattern, text):
            raise ValueError(
                "PII detected in a chunk. Embedding blocked."
            )


def load_processed_chunks():
    """Load processed chunks and group by document."""

    data = json.loads(INPUT_FILE.read_text(encoding="utf-8"))

    grouped = defaultdict(list)

    for item in data:
        content = item["content"]
        metadata = item["metadata"]

        check_pii(content)

        grouped[metadata["document_hash"]].append(item)

    return grouped


def main():
    print("Loading processed documents...")

    grouped_documents = load_processed_chunks()

    print(f"Documents available: {len(grouped_documents)}")

    new_documents = []
    skipped_documents = 0
    replaced_documents = 0

    with psycopg.connect(**DB_CONFIG) as connection:
        register_vector(connection)

        with connection.cursor() as cursor:

            for document_hash, chunks in grouped_documents.items():

                document_metadata = chunks[0]["metadata"]
                source_path = document_metadata["source_path"]

                cursor.execute(
                    """
                    SELECT document_hash
                    FROM pdf_documents
                    WHERE document_hash = %s
                    """,
                    (document_hash,)
                )

                if cursor.fetchone():
                    skipped_documents += 1
                    print(
                        f"Unchanged document skipped: "
                        f"{document_metadata['source']}"
                    )
                    continue

                # Remove previous version if the file changed.
                cursor.execute(
                    """
                    SELECT document_hash
                    FROM pdf_documents
                    WHERE source_path = %s
                    """,
                    (source_path,)
                )

                old_versions = cursor.fetchall()

                for (old_hash,) in old_versions:
                    cursor.execute(
                        "DELETE FROM pdf_chunks WHERE document_hash = %s",
                        (old_hash,)
                    )

                    cursor.execute(
                        "DELETE FROM pdf_documents WHERE document_hash = %s",
                        (old_hash,)
                    )

                    replaced_documents += 1

                new_documents.append(
                    (document_hash, chunks, document_metadata)
                )

            # Load the embedding model only when new documents exist.
            if new_documents:
                print("\nLoading embedding model...")
                model = SentenceTransformer(MODEL_NAME)

                for document_hash, chunks, metadata in new_documents:

                    texts = [item["content"] for item in chunks]

                    embeddings = model.encode(
                        texts,
                        normalize_embeddings=True
                    )

                    cursor.execute(
                        """
                        INSERT INTO pdf_documents
                        (document_hash, source_path, file_name, category)
                        VALUES (%s, %s, %s, %s)
                        """,
                        (
                            document_hash,
                            metadata["source_path"],
                            metadata["source"],
                            metadata["category"],
                        )
                    )

                    for item, embedding in zip(chunks, embeddings):

                        cursor.execute(
                            """
                            INSERT INTO pdf_chunks
                            (content, embedding, document_hash,
                             chunk_hash, metadata)
                            VALUES (%s, %s, %s, %s, %s)
                            ON CONFLICT (document_hash, chunk_hash)
                            DO UPDATE SET
                                content = EXCLUDED.content,
                                embedding = EXCLUDED.embedding,
                                metadata = EXCLUDED.metadata
                            """,
                            (
                                item["content"],
                                embedding,
                                document_hash,
                                item["metadata"]["chunk_hash"],
                                Jsonb(item["metadata"]),
                            )
                        )

                    print(
                        f"Inserted: {metadata['source']} "
                        f"({len(chunks)} chunks)"
                    )

        connection.commit()

    print("\n========== INCREMENTAL INGESTION SUMMARY ==========")
    print(f"Documents available: {len(grouped_documents)}")
    print(f"New documents inserted: {len(new_documents)}")
    print(f"Unchanged documents skipped: {skipped_documents}")
    print(f"Previous document versions replaced: {replaced_documents}")

    with psycopg.connect(**DB_CONFIG) as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT COUNT(*) FROM pdf_documents")
            print(f"Total documents in database: {cursor.fetchone()[0]}")

            cursor.execute("SELECT COUNT(*) FROM pdf_chunks")
            print(f"Total chunks in database: {cursor.fetchone()[0]}")


if __name__ == "__main__":
    main()

