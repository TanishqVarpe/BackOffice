"""Database setup, synthetic seed data, and support lookup helpers."""

import sqlite3
import re
from pathlib import Path

from database.models import Customer, Order, Product

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "backoffice.sqlite3"

CUSTOMERS = [
    ("Avery Morgan", "avery.morgan@example.com"),
    ("Jordan Lee", "jordan.lee@example.com"),
    ("Taylor Patel", "taylor.patel@example.com"),
    ("Casey Nguyen", "casey.nguyen@example.com"),
    ("Riley Garcia", "riley.garcia@example.com"),
    ("Morgan Kim", "morgan.kim@example.com"),
    ("Cameron Singh", "cameron.singh@example.com"),
    ("Quinn Brown", "quinn.brown@example.com"),
    ("Jamie Wilson", "jamie.wilson@example.com"),
    ("Drew Chen", "drew.chen@example.com"),
    ("Skyler Davis", "skyler.davis@example.com"),
    ("Reese Thompson", "reese.thompson@example.com"),
    ("Parker Shah", "parker.shah@example.com"),
    ("Rowan Martin", "rowan.martin@example.com"),
    ("Emerson Clark", "emerson.clark@example.com"),
    ("Dakota Robinson", "dakota.robinson@example.com"),
    ("Finley Adams", "finley.adams@example.com"),
    ("Sage Walker", "sage.walker@example.com"),
    ("Elliot Scott", "elliot.scott@example.com"),
    ("Harper Young", "harper.young@example.com"),
    ("Alex Rivera", "alex.rivera@example.com"),
    ("Blake Cooper", "blake.cooper@example.com"),
    ("Samira Khan", "samira.khan@example.com"),
    ("Noah Turner", "noah.turner@example.com"),
    ("Milan Desai", "milan.desai@example.com"),
    ("Robin Evans", "robin.evans@example.com"),
    ("Charlie Baker", "charlie.baker@example.com"),
    ("Amari Johnson", "amari.johnson@example.com"),
    ("Kendall Wright", "kendall.wright@example.com"),
    ("Payton Hall", "payton.hall@example.com"),
]

PRODUCTS = [
    ("AUD-100", "Wireless headphones", "Audio", "Over-ear Bluetooth headphones with active noise cancellation.", 129.99, 0.00, 24, "in_stock"),
    ("TV-420", "4K television", "TV & video", "55-inch 4K UHD smart television.", 549.99, 24.99, 24, "in_stock"),
    ("CMP-210", "Laptop", "Computers", "14-inch laptop with 16 GB memory and 512 GB storage.", 899.99, 0.00, 24, "in_stock"),
    ("AUD-220", "Bluetooth speaker", "Audio", "Portable waterproof Bluetooth speaker.", 79.99, 6.99, 12, "in_stock"),
    ("WEA-110", "Smart watch", "Wearables", "GPS smart watch with heart-rate monitoring.", 229.99, 0.00, 12, "in_stock"),
    ("TAB-310", "Tablet", "Computers", "10-inch tablet with 128 GB storage.", 329.99, 0.00, 12, "in_stock"),
    ("GAM-500", "Gaming console", "Gaming", "Current-generation home gaming console.", 499.99, 0.00, 12, "in_stock"),
    ("CAM-410", "Mirrorless camera", "Cameras", "24-megapixel mirrorless camera body.", 749.99, 0.00, 24, "in_stock"),
    ("HOM-130", "Robot vacuum", "Smart home", "Wi-Fi robot vacuum with mapping.", 279.99, 0.00, 12, "in_stock"),
    ("NET-120", "Wi-Fi router", "Networking", "Dual-band Wi-Fi 6 router.", 119.99, 0.00, 12, "in_stock"),
    ("ACC-101", "Mechanical keyboard", "Accessories", "Compact mechanical keyboard with backlit keys.", 89.99, 6.99, 12, "in_stock"),
    ("ACC-102", "USB-C dock", "Accessories", "Multi-port USB-C dock with HDMI and Ethernet.", 109.99, 0.00, 12, "in_stock"),
    ("STO-201", "Portable SSD", "Storage", "1 TB portable USB-C solid-state drive.", 99.99, 6.99, 36, "in_stock"),
    ("AUD-105", "Noise-cancelling earbuds", "Audio", "True wireless earbuds with noise cancellation.", 149.99, 0.00, 12, "in_stock"),
    ("HOM-135", "Smart thermostat", "Smart home", "Programmable Wi-Fi thermostat.", 179.99, 0.00, 24, "in_stock"),
    ("ACC-205", "27-inch monitor", "Computers", "27-inch QHD IPS monitor.", 249.99, 14.99, 24, "in_stock"),
    ("GAM-230", "Wireless gaming controller", "Gaming", "Wireless controller compatible with PC and console.", 69.99, 6.99, 12, "in_stock"),
    ("CAM-215", "Action camera", "Cameras", "Compact 4K action camera with waterproof case.", 299.99, 0.00, 12, "in_stock"),
    ("HOM-140", "Smart security camera", "Smart home", "Indoor 2K camera with motion alerts.", 59.99, 6.99, 12, "in_stock"),
    ("PWR-301", "Power bank", "Accessories", "20,000 mAh USB-C portable power bank.", 49.99, 6.99, 12, "in_stock"),
    ("ACC-310", "Wireless mouse", "Accessories", "Rechargeable ergonomic wireless mouse.", 39.99, 6.99, 12, "in_stock"),
    ("NET-230", "Mesh Wi-Fi 2-pack", "Networking", "Two-node mesh Wi-Fi 6 system.", 199.99, 0.00, 12, "in_stock"),
    ("AUD-310", "Soundbar", "Audio", "2.1-channel soundbar with wireless subwoofer.", 249.99, 14.99, 24, "in_stock"),
    ("STO-230", "2 TB external hard drive", "Storage", "Portable 2 TB USB external hard drive.", 79.99, 6.99, 24, "in_stock"),
    ("WEA-215", "Fitness tracker", "Wearables", "Water-resistant activity and sleep tracker.", 59.99, 6.99, 12, "in_stock"),
    ("HOM-225", "Smart light starter kit", "Smart home", "Three smart bulbs and a wireless hub.", 89.99, 6.99, 12, "in_stock"),
    ("ACC-401", "USB-C charger", "Accessories", "65 W USB-C wall charger.", 34.99, 6.99, 12, "in_stock"),
    ("CAM-320", "Mirrorless camera lens", "Cameras", "50 mm prime lens for compatible mirrorless cameras.", 399.99, 0.00, 24, "in_stock"),
    ("CMP-330", "Laptop stand", "Accessories", "Adjustable aluminum laptop stand.", 44.99, 6.99, 12, "in_stock"),
    ("GAM-410", "Gaming headset", "Gaming", "Wireless surround-sound gaming headset.", 159.99, 0.00, 12, "in_stock"),
]


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database() -> None:
    """Create tables and seed 30 fictional customers with one order each."""
    with connect() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE
            );
            CREATE TABLE IF NOT EXISTS orders (
                id TEXT PRIMARY KEY,
                customer_id INTEGER NOT NULL REFERENCES customers(id),
                product TEXT NOT NULL,
                status TEXT NOT NULL,
                order_date TEXT NOT NULL,
                estimated_delivery TEXT NOT NULL,
                tracking_number TEXT NOT NULL,
                amount REAL NOT NULL,
                unit_price REAL NOT NULL DEFAULT 0,
                delivery_fee REAL NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS products (
                sku TEXT PRIMARY KEY,
                name TEXT NOT NULL UNIQUE,
                category TEXT NOT NULL,
                description TEXT NOT NULL,
                unit_price REAL NOT NULL,
                delivery_fee REAL NOT NULL,
                warranty_months INTEGER NOT NULL,
                availability TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS processed_messages (
                message_id TEXT PRIMARY KEY,
                category TEXT NOT NULL,
                outcome TEXT NOT NULL,
                processed_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                message_id TEXT NOT NULL UNIQUE,
                customer_id INTEGER REFERENCES customers(id),
                category TEXT NOT NULL,
                summary TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
        """)
        # Migrate databases created before order-level price and delivery fields existed.
        order_columns = {row["name"] for row in conn.execute("PRAGMA table_info(orders)")}
        if "unit_price" not in order_columns:
            conn.execute("ALTER TABLE orders ADD COLUMN unit_price REAL NOT NULL DEFAULT 0")
        if "delivery_fee" not in order_columns:
            conn.execute("ALTER TABLE orders ADD COLUMN delivery_fee REAL NOT NULL DEFAULT 0")

        for product in PRODUCTS:
            conn.execute(
                """INSERT OR IGNORE INTO products
                   (sku, name, category, description, unit_price, delivery_fee,
                    warranty_months, availability)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                product,
            )

        for index, (name, email) in enumerate(CUSTOMERS, start=1):
            conn.execute(
                "INSERT OR IGNORE INTO customers(id, name, email) VALUES (?, ?, ?)",
                (index, name, email),
            )
            statuses = ("shipped", "processing", "delivered", "delayed", "shipped")
            status = statuses[(index - 1) % len(statuses)]
            product = PRODUCTS[(index - 1) % len(PRODUCTS)]
            conn.execute(
                """INSERT OR IGNORE INTO orders
                   (id, customer_id, product, status, order_date, estimated_delivery,
                    tracking_number, amount, unit_price, delivery_fee)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (f"ORD-{20260000 + index}", index, product[1],
                 status, f"2026-11-{((index - 1) % 20) + 1:02d}",
                 f"2026-12-{((index - 1) % 20) + 1:02d}", f"SYN{index:010d}",
                 round(product[4] + product[5], 2), product[4], product[5]),
            )

            # Reconcile the original synthetic sample orders with their catalogue prices.
            conn.execute(
                """UPDATE orders SET unit_price = ?, delivery_fee = ?, amount = ?
                   WHERE id = ? AND unit_price = 0""",
                (product[4], product[5], round(product[4] + product[5], 2),
                 f"ORD-{20260000 + index}"),
            )


def find_customer_and_orders(email: str) -> tuple[Customer | None, list[Order]]:
    with connect() as conn:
        row = conn.execute(
            "SELECT id, name, email FROM customers WHERE lower(email) = lower(?)",
            (email.strip(),),
        ).fetchone()
        if row is None:
            return None, []
        customer = Customer(**dict(row))
        rows = conn.execute(
            """SELECT id, customer_id, product, status, order_date,
                      estimated_delivery, tracking_number, amount, unit_price,
                      delivery_fee
               FROM orders WHERE customer_id = ? ORDER BY order_date DESC""",
            (customer.id,),
        ).fetchall()
        return customer, [Order(**dict(item)) for item in rows]


def search_products(query: str, limit: int = 5) -> list[Product]:
    """Find catalogue entries whose name, category, or description matches a query."""
    stop_words = {
        "about", "and", "are", "can", "could", "do", "does", "for", "from",
        "have", "hello", "hey", "how", "i", "in", "is", "it", "me", "my",
        "of", "please", "price", "product", "shipping", "tell", "the", "this",
        "to", "what", "when", "where", "which", "would", "you", "your",
        "cost", "much", "delivery", "fee", "fees", "including", "with",
    }
    terms = [term for term in re.findall(r"[a-z0-9]+", query.lower())
             if len(term) > 2 and term not in stop_words]
    if not terms:
        return []
    with connect() as conn:
        rows = conn.execute(
            """SELECT sku, name, category, description, unit_price, delivery_fee,
                      warranty_months, availability
               FROM products ORDER BY name"""
        ).fetchall()
    ranked = []
    for row in rows:
        name_terms = set(re.findall(r"[a-z0-9]+", row["name"].lower()))
        category_terms = set(re.findall(r"[a-z0-9]+", row["category"].lower()))
        description_terms = set(re.findall(r"[a-z0-9]+", row["description"].lower()))
        all_terms = name_terms | category_terms | description_terms
        score = sum(5 if term in name_terms else 2 if term in category_terms else 1
                    for term in terms
                    if term in all_terms)
        if score:
            ranked.append((score, Product(**dict(row))))
    ranked.sort(key=lambda item: (-item[0], item[1].name))
    return [product for _, product in ranked[:limit]]


def is_processed(message_id: str) -> bool:
    with connect() as conn:
        return conn.execute(
            "SELECT 1 FROM processed_messages WHERE message_id = ?", (message_id,)
        ).fetchone() is not None


def record_message(message_id: str, category: str, outcome: str) -> None:
    with connect() as conn:
        conn.execute(
            "INSERT OR IGNORE INTO processed_messages(message_id, category, outcome) VALUES (?, ?, ?)",
            (message_id, category, outcome),
        )


def record_ticket(message_id: str, customer_id: int | None, category: str,
                  summary: str, status: str) -> None:
    with connect() as conn:
        conn.execute(
            """INSERT OR IGNORE INTO tickets
               (message_id, customer_id, category, summary, status)
               VALUES (?, ?, ?, ?, ?)""",
            (message_id, customer_id, category, summary, status),
        )
