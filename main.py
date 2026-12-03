
import pymupdf
from pathlib import Path

# File paths
PDF_PATH = Path("pdfs/sample.pdf")
OUTPUT_DIR = Path("outputs")
TEXT_OUTPUT = OUTPUT_DIR / "extracted_text.txt"
CHUNK_OUTPUT = OUTPUT_DIR / "chunks.txt"


def extract_pdf_text(pdf_path):
    """Extract text from a PDF page by page."""

    document = pymupdf.open(pdf_path)
    extracted_pages = []

    print(f"Total pages: {len(document)}")

    for page_number, page in enumerate(document, start=1):
        text = page.get_text("text")

        print(f"\n--- PAGE {page_number} ---")
        print(text[:1000])

        extracted_pages.append(
            f"\n--- PAGE {page_number} ---\n{text}"
        )

    document.close()

    return "\n".join(extracted_pages)


def chunk_text(text, chunk_size=500, overlap=100):
    """Divide text into overlapping chunks."""

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "Overlap must be smaller than chunk size"
        )

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])

        start += chunk_size - overlap

    return chunks


def main():
    # Check whether PDF exists
    if not PDF_PATH.exists():
        print("PDF file not found!")
        return

    # Create output directory
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # Extract PDF text
    extracted_text = extract_pdf_text(PDF_PATH)

    # Save extracted text
    TEXT_OUTPUT.write_text(
        extracted_text,
        encoding="utf-8"
    )

    print("\nPDF extraction completed!")
    print(f"Extracted text saved to: {TEXT_OUTPUT}")

    # Generate overlapping chunks
    chunks = chunk_text(
        extracted_text,
        chunk_size=500,
        overlap=100
    )

    print("\nTotal chunks:", len(chunks))

    # Display and save chunks
    chunk_results = []

    for index, chunk in enumerate(chunks, start=1):
        print(f"\n--- CHUNK {index} ---")
        print(chunk)

        chunk_results.append(
            f"\n--- CHUNK {index} ---\n{chunk}"
        )

    CHUNK_OUTPUT.write_text(
        "\n".join(chunk_results),
        encoding="utf-8"
    )

    print("\nChunking completed!")
    print(f"Chunks saved to: {CHUNK_OUTPUT}")


if __name__ == "__main__":
    main()
