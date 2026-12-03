
import hashlib
import json
import re
import unicodedata
from pathlib import Path

import pymupdf


DOCUMENT_DIR = Path("documents")
OUTPUT_FILE = Path("outputs/processed_chunks.json")

CHUNK_SIZE = 500
CHUNK_OVERLAP = 100


def calculate_hash(value):
    """Generate SHA-256 hash."""
    return hashlib.sha256(value).hexdigest()


def clean_text(text):
    """Normalize and clean extracted text."""

    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"[\x00-\x08\x0b-\x1f\x7f]", " ", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def scan_and_redact_pii(text):
    """Detect and redact common PII patterns."""

    patterns = {
        "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        "phone": r"(?<!\d)(?:\+?\d{1,3}[-.\s]?)?(?:\(?\d{3}\)?[-.\s]?)\d{3}[-.\s]?\d{4}(?!\d)",
        "ssn": r"\b\d{3}-\d{2}-\d{4}\b",
    }

    counts = {}

    for pii_type, pattern in patterns.items():
        matches = re.findall(pattern, text)

        counts[pii_type] = len(matches)

        text = re.sub(
            pattern,
            f"[REDACTED_{pii_type.upper()}]",
            text
        )

    return text, counts


def chunk_text(text):
    """Create overlapping text chunks."""

    chunks = []
    start = 0

    while start < len(text):
        end = start + CHUNK_SIZE
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks


def process_documents():
    """Extract, clean, scan, enrich and deduplicate documents."""

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    processed_documents = set()
    processed_chunks = set()

    all_chunks = []

    total_files = 0
    duplicate_documents = 0
    duplicate_chunks = 0
    total_pii_detected = 0

    pdf_files = sorted(DOCUMENT_DIR.rglob("*.pdf"))

    print(f"PDF files discovered: {len(pdf_files)}")

    for pdf_path in pdf_files:
        total_files += 1

        document_bytes = pdf_path.read_bytes()
        document_hash = calculate_hash(document_bytes)

        # Document-level deduplication
        if document_hash in processed_documents:
            duplicate_documents += 1
            print(f"Duplicate document skipped: {pdf_path.name}")
            continue

        processed_documents.add(document_hash)

        category = pdf_path.parent.name

        with pymupdf.open(pdf_path) as document:

            for page_number, page in enumerate(document, start=1):

                raw_text = page.get_text("text")

                cleaned = clean_text(raw_text)

                safe_text, pii_counts = scan_and_redact_pii(cleaned)

                total_pii_detected += sum(pii_counts.values())

                page_chunks = chunk_text(safe_text)

                for chunk_index, chunk in enumerate(page_chunks, start=1):

                    chunk_hash = calculate_hash(
                        chunk.lower().encode("utf-8")
                    )

                    # Chunk-level deduplication
                    if chunk_hash in processed_chunks:
                        duplicate_chunks += 1
                        continue

                    processed_chunks.add(chunk_hash)

                    all_chunks.append({
                        "content": chunk,
                        "metadata": {
                            "source": pdf_path.name,
                            "source_path": str(pdf_path),
                            "category": category,
                            "page_number": page_number,
                            "chunk_index": chunk_index,
                            "document_hash": document_hash,
                            "chunk_hash": chunk_hash,
                            "pii_redacted": sum(pii_counts.values()) > 0,
                        }
                    })

    OUTPUT_FILE.write_text(
        json.dumps(all_chunks, indent=4),
        encoding="utf-8"
    )

    print("\n========== PROCESSING SUMMARY ==========")
    print(f"PDF files discovered: {total_files}")
    print(f"Unique documents processed: {len(processed_documents)}")
    print(f"Duplicate documents skipped: {duplicate_documents}")
    print(f"Duplicate chunks skipped: {duplicate_chunks}")
    print(f"PII patterns detected: {total_pii_detected}")
    print(f"Unique chunks generated: {len(all_chunks)}")
    print(f"Output saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    process_documents()
