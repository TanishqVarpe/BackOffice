"""Typed values passed through the email support workflow."""

from dataclasses import dataclass, field


@dataclass
class EmailState:
    message: dict
    customer: object | None = None
    orders: list[dict] = field(default_factory=list)
    catalog: list[dict] = field(default_factory=list)
    category: str = "other"
    summary: str = ""
    needs_human: bool = False
    reply: str = ""
    order_number: str | None = None
    matched_order: dict | None = None
    outcome: str = "pending"
    reason: str = ""
