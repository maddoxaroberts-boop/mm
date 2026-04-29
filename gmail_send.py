"""Send a plain-text email via the user's Gmail account."""
import base64
import os
from email.message import EmailMessage

from googleapiclient.discovery import build

from auth import get_credentials


def _service():
    return build("gmail", "v1", credentials=get_credentials(), cache_discovery=False)


def send(to_addr: str, subject: str, body: str) -> str:
    msg = EmailMessage()
    msg["To"] = to_addr
    sender = os.environ.get("SENDER_EMAIL", "").strip()
    if sender:
        name = os.environ.get("SENDER_NAME", "").strip()
        msg["From"] = f"{name} <{sender}>" if name else sender
    msg["Subject"] = subject
    msg.set_content(body)
    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    sent = _service().users().messages().send(userId="me", body={"raw": raw}).execute()
    return sent.get("id", "")
