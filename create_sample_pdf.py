
import pymupdf
from pathlib import Path

PDF_PATH = Path("pdfs/sample.pdf")

pages_content = [
    """
DATA ENGINEERING FUNDAMENTALS

Data engineering is the process of collecting, transforming,
storing, and delivering data for analytics and business
intelligence. Data engineers build reliable data pipelines
that move information from different sources into centralized
storage systems.

A data pipeline typically includes data extraction,
transformation, validation, and loading. These steps are
commonly known as ETL. In modern cloud environments,
ELT is also widely used.

DATA WAREHOUSING

A data warehouse is a centralized repository designed
for analytical queries and reporting. It stores structured
and historical data from multiple business systems.

A data lake stores large amounts of raw data in different
formats, including structured, semi-structured, and
unstructured data.
""",
    """
DATABASES AND DATA STORAGE

Relational databases organize information into tables
containing rows and columns. PostgreSQL and MySQL are
examples of relational database management systems.

SQL is used to retrieve, insert, update, and delete data.
Primary keys uniquely identify records, while foreign keys
establish relationships between tables.

DATA TRANSFORMATION

Data transformation improves the quality and consistency
of raw information. Common operations include removing
duplicates, handling missing values, standardizing formats,
and validating business rules.

Python libraries such as pandas are frequently used
for data cleaning and transformation tasks.
""",
    """
DATA PIPELINES AND ORCHESTRATION

Data orchestration coordinates the execution of multiple
tasks in a data pipeline. Apache Airflow and Prefect are
examples of orchestration platforms.

A workflow can contain tasks for extracting source data,
cleaning records, loading a warehouse, and generating
reports. Dependencies determine the order in which
these tasks execute.

DATA QUALITY AND MONITORING

Data quality checks help ensure that information is
accurate, complete, consistent, and reliable.

Common checks include null-value validation, uniqueness,
data type validation, and range checks.

Monitoring helps identify pipeline failures and unusual
changes in data. Reliable pipelines should include logging,
error handling, and retry mechanisms.
"""
]

document = pymupdf.open()

for content in pages_content:
    page = document.new_page()
    page.insert_textbox(
        pymupdf.Rect(50, 50, 550, 780),
        content.strip(),
        fontsize=12,
        fontname="helv",
        lineheight=1.5
    )

PDF_PATH.parent.mkdir(parents=True, exist_ok=True)
document.save(PDF_PATH)
document.close()

print(f"Sample PDF created successfully: {PDF_PATH}")
print("Total pages:", len(pages_content))
