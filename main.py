import json
import time
import signal

from config import POLL_INTERVAL_SECONDS
from sqs import receive_message, delete_message
from ai import generate_suggestion
from postgres import get_connection

SHOULD_RUN = True


def shutdown_handler(signum, frame):
    global SHOULD_RUN
    print("\nShutdown signal received. Worker will stop after current job...")
    SHOULD_RUN = False


signal.signal(signal.SIGINT, shutdown_handler)
signal.signal(signal.SIGTERM, shutdown_handler)


def process_message(message):
    conn = None
    cur = None
    job_id = None

    try:
        body = json.loads(message.get("Body", "{}"))

        if body.get("type") != "job_created":
            print("Unsupported message type")
            return

        payload = body.get("payload", {})
        job_id = payload.get("id")

        if not job_id:
            raise ValueError("Missing job id")

        print(f"Processing job {job_id}")

        conn = get_connection()
        cur = conn.cursor()

        cur.execute(
            "SELECT description FROM jobs WHERE id = %s",
            (job_id,)
        )
        row = cur.fetchone()

        if not row:
            raise Exception("Job not found")

        description = row[0]

        cur.execute(
            "UPDATE jobs SET status = %s WHERE id = %s",
            ("processing", job_id)
        )
        conn.commit()

        suggestion = generate_suggestion(description)

        cur.execute(
            """
            UPDATE jobs
            SET status = %s, suggestion = %s
            WHERE id = %s
            """,
            ("completed", suggestion, job_id)
        )
        conn.commit()

        print(f"Job {job_id} completed")

    except Exception as e:
        print(f"Job {job_id or 'UNKNOWN'} failed: {e}")

        if conn and cur and job_id:
            cur.execute(
                "UPDATE jobs SET status = %s WHERE id = %s",
                ("failed", job_id)
            )
            conn.commit()

    finally:
        receipt = message.get("ReceiptHandle")
        if receipt:
            delete_message(receipt)

        if cur:
            cur.close()
        if conn:
            conn.close()


def main():
    print("AI Worker started...")

    while SHOULD_RUN:
        try:
            message = receive_message()

            if message:
                process_message(message)
            else:
                time.sleep(POLL_INTERVAL_SECONDS)

        except Exception as e:
            print("Worker loop error:", e)
            time.sleep(2)

    print("Worker stopped cleanly.")


if __name__ == "__main__":
    main()
