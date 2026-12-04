"""
Load the Olist CSVs into a single SQLite database so the analysis is done in SQL,
not in pandas. Querying a real multi-table schema is the point of this project.

Run:  python src/build_db.py
Out:  data/olist.db
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
DB = ROOT / "data" / "olist.db"

DATE_COLS = {
    "olist_orders_dataset.csv": [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ],
    "olist_order_reviews_dataset.csv": ["review_creation_date", "review_answer_timestamp"],
    "olist_order_items_dataset.csv": ["shipping_limit_date"],
}

TABLES = {
    "olist_customers_dataset.csv": "customers",
    "olist_orders_dataset.csv": "orders",
    "olist_order_items_dataset.csv": "order_items",
    "olist_order_payments_dataset.csv": "payments",
    "olist_order_reviews_dataset.csv": "reviews",
    "olist_products_dataset.csv": "products",
    "olist_sellers_dataset.csv": "sellers",
    "product_category_name_translation.csv": "category_translation",
}


def main() -> None:
    if DB.exists():
        DB.unlink()

    conn = sqlite3.connect(DB)
    conn.execute("PRAGMA journal_mode = WAL")

    for fname, table in TABLES.items():
        path = RAW / fname
        if not path.exists():
            raise SystemExit(f"missing {path} - run src/download_data.py first")

        df = pd.read_csv(path, dtype=str, keep_default_na=False, na_values=[""])

        # Normalise timestamp columns to a format SQLite's julianday() accepts.
        for col in DATE_COLS.get(fname, []):
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors="coerce").dt.strftime("%Y-%m-%d %H:%M:%S")

        # Numeric columns kept as text would break SUM/AVG; coerce the ones we aggregate.
        numeric = {
            "olist_order_items_dataset.csv": ["price", "freight_value"],
            "olist_order_payments_dataset.csv": ["payment_installments", "payment_value"],
            "olist_order_reviews_dataset.csv": ["review_score"],
            "olist_products_dataset.csv": [
                "product_name_lenght",
                "product_description_lenght",
                "product_photos_qty",
                "product_weight_g",
                "product_length_cm",
                "product_height_cm",
                "product_width_cm",
            ],
        }.get(fname, [])
        for col in numeric:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")

        df.to_sql(table, conn, if_exists="replace", index=False)
        print(f"loaded {table:22s} {len(df):>7,} rows  x {df.shape[1]} cols")

    # Indexes on the join keys. Without these the multi-table queries are unusable.
    idx = [
        "CREATE INDEX IF NOT EXISTS ix_orders_order ON orders(order_id)",
        "CREATE INDEX IF NOT EXISTS ix_orders_customer ON orders(customer_id)",
        "CREATE INDEX IF NOT EXISTS ix_items_order ON order_items(order_id)",
        "CREATE INDEX IF NOT EXISTS ix_items_product ON order_items(product_id)",
        "CREATE INDEX IF NOT EXISTS ix_items_seller ON order_items(seller_id)",
        "CREATE INDEX IF NOT EXISTS ix_pay_order ON payments(order_id)",
        "CREATE INDEX IF NOT EXISTS ix_rev_order ON reviews(order_id)",
        "CREATE INDEX IF NOT EXISTS ix_cust_id ON customers(customer_id)",
        "CREATE INDEX IF NOT EXISTS ix_prod_id ON products(product_id)",
    ]
    for stmt in idx:
        conn.execute(stmt)
    conn.commit()

    n = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
    print(f"\norders table: {n:,} rows")
    conn.close()
    print(f"wrote {DB}")


if __name__ == "__main__":
    main()
