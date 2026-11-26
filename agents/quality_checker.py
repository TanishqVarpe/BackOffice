"""Deterministic checks before a reply can be sent."""

import re

UNSAFE_PATTERNS = (
    r"\b(refund(ed)?|reimburse(d|ment)?|replacement approved|cancelled|canceled)\b",
    r"\b(guarantee|guaranteed|definitely arrive|will arrive by)\b",
)


def check_reply(reply: str, *, needs_human: bool, customer_matched: bool) -> tuple[bool, str]:
    if needs_human:
        return False, "Flagged for human review by the support agent."
    if not customer_matched:
        return False, "Sender is not in the customer database; review before replying."
    if not reply.strip() or len(reply) > 3000:
        return False, "Reply is empty or exceeds the length limit."
    if any(re.search(pattern, reply, re.IGNORECASE) for pattern in UNSAFE_PATTERNS):
        return False, "Reply appears to promise an unverified refund, replacement, cancellation, or delivery."
    return True, "Passed checks."
