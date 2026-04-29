"""Email leads whose website is built and status is set to 'ready'."""
import os
import time

from dotenv import load_dotenv

from email_template import build_body, build_subject
from gmail_send import send as gmail_send
from sheets import fetch_ready_rows, mark_emailed, mark_failed


def send_pending() -> int:
    rows = fetch_ready_rows()
    if not rows:
        print("No leads ready to email.")
        return 0
    sent = 0
    for row_number, record in rows:
        to_addr = record.get("email", "").strip()
        subject = build_subject(record)
        body = build_body(record)
        try:
            msg_id = gmail_send(to_addr, subject, body)
            mark_emailed(row_number, note=f"gmail_id={msg_id}")
            sent += 1
            print(f"Sent to {record.get('business_name')} <{to_addr}> ({msg_id})")
        except Exception as e:
            mark_failed(row_number, str(e))
            print(f"[fail] row {row_number}: {e}")
        time.sleep(float(os.environ.get("SEND_DELAY_SECONDS", "3")))
    return sent


if __name__ == "__main__":
    load_dotenv()
    send_pending()
