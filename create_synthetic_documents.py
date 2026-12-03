
import pymupdf
from pathlib import Path

DOCUMENTS = {
    "finance": {
        "budget_management.pdf": """
FINANCE: BUDGET MANAGEMENT

Budget management is the process of planning, monitoring,
and controlling an organization's income and expenses.

A monthly budget helps organizations allocate money to
departments, monitor spending, and identify unnecessary costs.

Financial teams compare actual expenditure with planned
budgets. Variance analysis helps identify differences and
supports better financial decisions.

Organizations should review budgets regularly and maintain
accurate financial records.
""",
        "payment_processing.pdf": """
FINANCE: PAYMENT PROCESSING

Payment processing manages transactions between customers,
merchants, banks, and payment service providers.

A typical payment workflow includes payment initiation,
authorization, transaction verification, settlement,
and confirmation.

Payment security requires encryption, access controls,
transaction monitoring, and fraud detection.

Organizations should reconcile payment records regularly
to identify failed, duplicated, or suspicious transactions.
"""
    },
    "technology": {
        "api_security.pdf": """
TECHNOLOGY: API SECURITY

An Application Programming Interface (API) allows different
software applications to communicate and exchange data.

API security protects applications from unauthorized access.
Common security controls include authentication,
authorization, rate limiting, and input validation.

OAuth 2.0 is commonly used for delegated authorization.
API keys and access tokens should be stored securely.

Organizations should monitor API requests and maintain
audit logs to identify suspicious activities.
""",
        "cloud_backup.pdf": """
TECHNOLOGY: CLOUD BACKUP AND RECOVERY

Cloud backup stores copies of important data in remote
cloud infrastructure.

A backup strategy should define backup frequency,
retention periods, encryption, and recovery procedures.

The Recovery Point Objective (RPO) defines the maximum
acceptable amount of data loss measured in time.

The Recovery Time Objective (RTO) defines how quickly
a system should be restored after a disruption.

Organizations should test restoration procedures regularly
to verify that backups can be recovered successfully.
"""
    },
    "operations": {
        "inventory_management.pdf": """
OPERATIONS: INVENTORY MANAGEMENT

Inventory management controls the movement and storage
of products, raw materials, and finished goods.

An inventory management system tracks stock levels,
product movement, reorder points, and warehouse availability.

The reorder point identifies when new stock should be ordered.
Safety stock provides additional inventory to handle
unexpected demand or supply delays.

Accurate inventory records help prevent stockouts,
overstocking, and unnecessary storage expenses.
""",
        "customer_support.pdf": """
OPERATIONS: CUSTOMER SUPPORT MANAGEMENT

Customer support teams help customers resolve product,
service, billing, and account-related problems.

A support ticket records the customer issue, priority,
assigned agent, status, and resolution details.

Service Level Agreements (SLAs) define expected response
and resolution times.

Support teams monitor ticket volume, resolution time,
customer satisfaction, and reopened tickets.

Regular performance reviews help improve service quality.
"""
    }
}

def create_pdf(path, content):
    document = pymupdf.open()
    page = document.new_page()

    page.insert_textbox(
        pymupdf.Rect(50, 50, 550, 780),
        content.strip(),
        fontsize=12,
        fontname="helv",
        lineheight=1.5
    )

    path.parent.mkdir(parents=True, exist_ok=True)
    document.save(path)
    document.close()

    print(f"Created: {path}")


def main():
    total = 0

    for category, files in DOCUMENTS.items():
        for filename, content in files.items():
            path = Path("documents") / category / filename
            create_pdf(path, content)
            total += 1

    # Create an exact duplicate for deduplication testing.
    original = Path(
        "documents/finance/budget_management.pdf"
    )
    duplicate = Path(
        "documents/finance/budget_management_copy.pdf"
    )

    duplicate.write_bytes(original.read_bytes())

    print(f"Created exact duplicate: {duplicate}")
    print(f"\nUnique source documents: {total}")
    print("Total PDF files including duplicate:", total + 1)


if __name__ == "__main__":
    main()
