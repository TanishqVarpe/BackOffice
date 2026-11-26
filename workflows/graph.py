"""Orchestrate classify, lookup, draft, quality check, and optional send."""

from agents.classifier import classify_email
from agents.quality_checker import check_reply
from agents.resolver import draft_reply
from database.connection import (
    find_customer_and_orders,
    is_processed,
    record_message,
    record_ticket,
    search_products,
)
from email_service.gmail_sender import send_reply
from workflows.state import EmailState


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

    customer, orders = find_customer_and_orders(message.get("from_email", ""))
    state.customer = customer
    state.orders = [order.__dict__ for order in orders]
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

    # Refund, return, and cancellation cases require an employee decision.
    if state.category == "return_refund":
        state.needs_human = True
    sendable, state.reason = check_reply(
        state.reply,
        needs_human=state.needs_human,
        customer_matched=customer is not None,
    )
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
