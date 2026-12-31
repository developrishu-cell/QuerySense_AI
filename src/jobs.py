from src.complaint_service import data_update
from src.cleanup import delete_expired_complaints

import sys


def classification_job():
    processed = data_update()
    print(f"Classified complaints: {processed}")


def cleanup_job():
    deleted = delete_expired_complaints()
    print(f"Deleted complaints: {deleted}")


if __name__ == "__main__":

    if len(sys.argv) != 2:
        print("Usage: python -m src.jobs [classify|cleanup]")
        sys.exit(1)

    job = sys.argv[1]

    if job == "classify":
        classification_job()

    elif job == "cleanup":
        cleanup_job()

    else:
        print("Invalid job")
        sys.exit(1)
