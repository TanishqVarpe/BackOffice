"""Orchestrate classify, lookup, draft, quality check, and optional send."""

import re

from agents.classifier import classify_email
from agents.quality_checker import check_reply
from agents.resolver import draft_reply
from database.connection import (
    find_customer_and_orders,
    find_order_by_number,
    is_processed,
    record_message,
    record_ticket,
    search_products,
)
from email_service.gmail_sender import send_reply
from workflows.state import EmailState

ORDER_NUMBER_PATTERN = re.compile(
    r"\border(?:\s*(?:number|no\.?|id|#))?\s*"
    r"(?:(?:is|was)\s*)?[:#=]?\s*([A-Z0-9][A-Z0-9-]{2,})\b",
    re.IGNORECASE,
)


def extract_order_number(subject: str, body: str) -> str | None:
    for match in ORDER_NUMBER_PATTERN.finditer(f"{subject}\n{body}"):
        candidate = match.group(1).strip("-")
        if any(character.isdigit() for character in candidate):
            return candidate.upper()
    return None


def process_message(message: dict, *, send: bool = False) -> EmailState:
    state = EmailState(message=message)
    message_id = message["id"]
    if is_processed(message_id):
        state.outcome = "skipped"
        state.reason = "Message was already processed."
        return state

    classification = classify_email(message.get("subject", ""), message.get("body", ""))
    state.category = classification["category"]
    state.summary = classification["summary"]
    state.needs_human = classification["needs_human"]

    order_number = extract_order_number(
        message.get("subject", ""), message.get("body", "")
    )
    state.order_number = order_number
    sender_email = message.get("from_email", "").strip().lower()
    if order_number:
        order_customer, matched_order = find_order_by_number(order_number)
        if matched_order:
            state.matched_order = matched_order.__dict__
        if (
            order_customer
            and matched_order
            and order_customer.email
            and order_customer.email.strip().lower() == sender_email
        ):
            customer, orders = order_customer, [matched_order]
        else:
            customer, orders = None, []
    else:
        customer, orders = find_customer_and_orders(sender_email)
    state.customer = customer
    state.orders = [order.__dict__ for order in orders]
    order_unverified = order_number is not None and not orders
    products = search_products(
        f"{message.get('subject', '')} {message.get('body', '')}", limit=5
    )
    state.catalog = [product.__dict__ for product in products]
    draft = draft_reply(
        customer_name=customer.name if customer else None,
        subject=message.get("subject", ""),
        body=message.get("body", ""),
        category=state.category,
        summary=state.summary,
        orders=state.orders,
        catalog=state.catalog,
    )
    state.reply = draft["reply"]
    state.needs_human = state.needs_human or draft["needs_human"]
    state.needs_human = state.needs_human or order_unverified

    # Refund, return, and cancellation cases require an employee decision.
    if state.category == "return_refund":
        state.needs_human = True
    sendable, state.reason = check_reply(
        state.reply,
        needs_human=state.needs_human,
        customer_matched=customer is not None,
    )
    if order_unverified:
        state.reason = "Order number could not be verified for this sender; held for human review."
    if not sendable:
        state.outcome = "needs_human"
        if send:
            record_ticket(message_id, customer.id if customer else None,
                          state.category, state.summary, "needs_human")
            record_message(message_id, state.category, state.outcome)
        return state

    if send:
        send_reply(message, state.reply)
        state.outcome = "sent"
        state.reason = "Reply sent in the original email thread."
        record_ticket(message_id, customer.id, state.category, state.summary, "responded")
        record_message(message_id, state.category, state.outcome)
    else:
        state.outcome = "preview"
        state.reason = "Preview only; rerun with --send to send this reply."
    return state
