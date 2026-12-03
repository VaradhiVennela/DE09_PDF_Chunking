# DE09 – PDF Parsing, Chunking & Vector Search Pipeline

An end-to-end, orchestrated document processing pipeline that converts PDF files into searchable vector embeddings using PostgreSQL and pgvector.

## Project Overview

This project demonstrates a repeatable document-to-vector workflow with:

- PDF text extraction using PyMuPDF.
- Text cleaning and normalization.
- Configurable overlapping text chunking.
- Metadata enrichment and SHA-256 hashing.
- Duplicate document and chunk detection.
- PII detection and redaction before embedding.
- Semantic embeddings using Sentence Transformers.
- Incremental ingestion into PostgreSQL with pgvector.
- Retrieval evaluation using a 10-query test set.
- Pipeline orchestration and logging using Prefect.

## Architecture

```text
PDF Documents
     |
     v
Document Processing
(Extraction, Cleaning, PII Redaction)
     |
     v
Chunking & Metadata Enrichment
     |
     v
Duplicate Detection
     |
     v
Sentence Transformer Embeddings
     |
     v
PostgreSQL + pgvector
     |
     v
Semantic Retrieval
     |
     v
Retrieval Evaluation
(10 Test Queries)
```

Prefect orchestrates the processing, incremental ingestion, and retrieval evaluation tasks.

## Technology Stack

- Python 3.13+
- PyMuPDF
- Sentence Transformers
- all-MiniLM-L6-v2
- PostgreSQL 16
- pgvector
- Psycopg
- Prefect
- uv
- Docker

## Project Structure

```text
DE09_PDF_Chunking/
+-- documents/
¦   +-- finance/
¦   +-- operations/
¦   +-- technology/
+-- evaluation/
¦   +-- queries.json
¦   +-- results.json
+-- logs/
¦   +-- pipeline.log
+-- outputs/
¦   +-- extracted_text.txt
¦   +-- chunks.txt
¦   +-- processed_chunks.json
+-- pipeline/
¦   +-- document_processor.py
¦   +-- incremental_ingestion.py
¦   +-- evaluate_retrieval.py
¦   +-- flow.py
+-- docker-compose.yml
+-- pyproject.toml
+-- README.md
```

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/VaradhiVennela/DE09_PDF_Chunking.git
cd DE09_PDF_Chunking
```

### 2. Install dependencies

Install uv if it is not already installed, then run:

```bash
uv sync
```

### 3. Configure environment variables

Create a `.env` file in the project root:

```env
POSTGRES_PASSWORD=your_postgres_password
```

The `.env` file is excluded from Git.

### 4. Start PostgreSQL with pgvector

```bash
docker compose up -d
```

PostgreSQL is exposed on host port `5433`.

Configure the database connection in the pipeline scripts using your local credentials.

### 5. Initialize the database

Connect to the database:

```bash
docker exec -it de09_pgvector psql -U postgres -d pdf_vectors
```

Ensure the pgvector extension and the required `pdf_documents` and `pdf_chunks` tables, columns, and unique index are created before running ingestion. The `pdf_chunks` embedding column uses 384 dimensions.

## Run the Pipeline

Run the complete Prefect flow:

```bash
uv run python pipeline/flow.py
```

The flow executes:

1. Document processing.
2. Incremental vector ingestion.
3. Retrieval evaluation.

Execution logs are saved in `logs/pipeline.log`.

## Incremental Ingestion

The pipeline calculates SHA-256 hashes to identify document changes.

- Unchanged documents are skipped.
- Changed documents are reprocessed.
- Previous document chunks are replaced when a source PDF changes.
- New documents are embedded and inserted into the vector database.

This avoids unnecessary embedding work on unchanged files.

## PII Protection

The processing pipeline detects and redacts supported PII patterns, including:

- Email addresses.
- Phone numbers.
- Social Security Number-style patterns.

A PII check is performed before embedding. The synthetic PII test document is included to verify redaction behavior.

## Retrieval Evaluation

The evaluation dataset contains 10 test queries covering finance, payment processing, API security, cloud backup, inventory management, and customer support.

Retrieval uses cosine similarity and evaluates whether the expected source document appears in the top 3 results.

### Latest evaluation

| Metric | Result |
|---|---:|
| Test queries | 10 |
| Successful hits | 10 |
| Misses | 0 |
| Top K | 3 |
| Hit rate | 100% |

Results are stored in `evaluation/results.json`.

## Evidence

- `pipeline/` – processing, ingestion, evaluation, and orchestration code.
- `evaluation/results.json` – retrieval evaluation output.
- `logs/pipeline.log` – pipeline execution log.
- `outputs/` – processed text and chunk artifacts.

## Author

**Varadhi Vennela**

GitHub: [VaradhiVennela](https://github.com/VaradhiVennela)

---

This project was developed as part of the Week 4, Day 17 BI Data Engineering graded mini-project.
