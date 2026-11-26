"""SQLite data models and synthetic retail support data."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Customer:
    id: int
    name: str
    email: str


@dataclass(frozen=True)
class Order:
    id: str
    customer_id: int
    product: str
    status: str
    order_date: str
    estimated_delivery: str
    tracking_number: str
    amount: float
    unit_price: float = 0.0
    delivery_fee: float = 0.0


@dataclass(frozen=True)
class Product:
    sku: str
    name: str
    category: str
    description: str
    unit_price: float
    delivery_fee: float
    warranty_months: int
    availability: str
