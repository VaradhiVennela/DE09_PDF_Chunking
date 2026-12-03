
import logging
import subprocess
import sys
from pathlib import Path

from prefect import flow, task


BASE_DIR = Path(__file__).resolve().parent.parent
LOG_DIR = BASE_DIR / "logs"
LOG_FILE = LOG_DIR / "pipeline.log"

LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    force=True
)


def execute_script(script_name):
    """Execute a pipeline script and record its output."""

    script_path = BASE_DIR / "pipeline" / script_name

    logging.info("Starting %s", script_name)
    print(f"\nStarting: {script_name}")

    result = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=BASE_DIR,
        capture_output=True,
        text=True
    )

    if result.stdout:
        print(result.stdout)
        logging.info(result.stdout)

    if result.stderr:
        print(result.stderr)
        logging.info(result.stderr)

    if result.returncode != 0:
        logging.error("%s failed", script_name)
        raise RuntimeError(
            f"{script_name} failed with exit code "
            f"{result.returncode}"
        )

    logging.info("Completed %s successfully", script_name)
    print(f"Completed: {script_name}")


@task(name="Process Documents")
def process_documents_task():
    execute_script("document_processor.py")


@task(name="Incremental Ingestion")
def incremental_ingestion_task():
    execute_script("incremental_ingestion.py")


@task(name="Evaluate Retrieval")
def evaluate_retrieval_task():
    execute_script("evaluate_retrieval.py")


@flow(name="DE09 Document-to-Vector Pipeline")
def document_to_vector_pipeline():

    logging.info("========== PIPELINE STARTED ==========")
    print("\n========== DE09 PIPELINE STARTED ==========")

    process_documents_task()

    incremental_ingestion_task()

    evaluate_retrieval_task()

    logging.info("========== PIPELINE COMPLETED ==========")
    print("\n========== DE09 PIPELINE COMPLETED ==========")
    print(f"Execution log saved at: {LOG_FILE}")


if __name__ == "__main__":
    document_to_vector_pipeline()
