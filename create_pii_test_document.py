
import pymupdf
from pathlib import Path

output = Path("documents/operations/pii_test.pdf")

content = """
SYNTHETIC CUSTOMER CONTACT TEST

This document is created only to test PII detection.

Customer email: demo@example.com
Customer phone: 202-555-0147
Synthetic SSN: 123-45-6789

These values are fictional test data.
The pipeline should detect and redact them
before generating embeddings.
"""

document = pymupdf.open()
page = document.new_page()

page.insert_textbox(
    pymupdf.Rect(50, 50, 550, 780),
    content.strip(),
    fontsize=12,
    fontname="helv"
)

output.parent.mkdir(parents=True, exist_ok=True)
document.save(output)
document.close()

print(f"Synthetic PII test document created: {output}")
