"""Read message content from the Gmail inbox."""

import base64
from email.utils import parseaddr

from core.config import GMAIL_QUERY
from email_service.gmail_auth import get_gmail_service


def _decode_body(payload: dict) -> str:
    chunks = []

    def walk(part: dict) -> None:
        mime = part.get("mimeType", "")
        data = part.get("body", {}).get("data")
        if mime == "text/plain" and data:
            raw = base64.urlsafe_b64decode(data + "=" * (-len(data) % 4))
            chunks.append(raw.decode("utf-8", errors="replace"))
            return
        for child in part.get("parts", []):
            walk(child)

    walk(payload)
    return "\n".join(chunks).strip()


def _headers(payload: dict) -> dict[str, str]:
    return {h["name"].lower(): h["value"] for h in payload.get("headers", [])}


def list_unread_messages(max_results: int = 25) -> list[dict]:
    service = get_gmail_service()
    result = service.users().messages().list(
        userId="me", q=GMAIL_QUERY, maxResults=max_results
    ).execute()
    messages = []
    for item in result.get("messages", []):
        raw = service.users().messages().get(
            userId="me", id=item["id"], format="full"
        ).execute()
        payload = raw.get("payload", {})
        headers = _headers(payload)
        name, address = parseaddr(headers.get("from", ""))
        messages.append({
            "id": raw["id"],
            "thread_id": raw.get("threadId"),
            "from_name": name,
            "from_email": address,
            "subject": headers.get("subject", "(no subject)"),
            "message_id_header": headers.get("message-id", ""),
            "references": headers.get("references", ""),
            "body": _decode_body(payload) or raw.get("snippet", ""),
        })
    return messages
