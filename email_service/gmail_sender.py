"""Send an email reply in the original Gmail thread."""

import base64
from email.message import EmailMessage

from email.utils import parseaddr

from email_service.gmail_auth import get_gmail_service


def send_reply(message: dict, body: str) -> str:
    to_address = message.get("from_email", "").strip()
    _, to_address = parseaddr(to_address)
    if not to_address or "@" not in to_address:
        raise ValueError("The original sender does not have a valid reply address")

    subject = message.get("subject", "")
    if not subject.lower().startswith("re:"):
        subject = f"Re: {subject}"
    reply = EmailMessage()
    reply["To"] = to_address
    reply["Subject"] = subject
    if message.get("message_id_header"):
        reply["In-Reply-To"] = message["message_id_header"]
        refs = message.get("references", "").strip()
        reply["References"] = f"{refs} {message['message_id_header']}".strip()
    reply.set_content(body)

    encoded = base64.urlsafe_b64encode(reply.as_bytes()).decode("ascii")
    response = get_gmail_service().users().messages().send(
        userId="me", body={"raw": encoded, "threadId": message.get("thread_id")}
    ).execute()
    return response["id"]
