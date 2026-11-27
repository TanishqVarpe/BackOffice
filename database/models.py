"""Data models for the PostgreSQL retail dataset."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Customer:
    id: str
    name: str
    email: str


@dataclass(frozen=True)
class Order:
    id: str
    customer_id: str
    product: str
    status: str
    order_date: str
    estimated_delivery: str
    tracking_number: str
    amount: float
    unit_price: float | None = None
    delivery_fee: float | None = None


@dataclass(frozen=True)
class Product:
    sku: str
    name: str
    category: str
    description: str
    unit_price: float
    delivery_fee: float | None
    warranty_months: int
    availability: str
