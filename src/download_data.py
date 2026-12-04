"""
Download the Olist Brazilian e-commerce dataset (9 relational tables, ~99k orders).

Raw data is deliberately NOT committed to the repository. Run this script once to
populate data/raw/, then build_db.py to load it into SQLite.

Source: https://github.com/olist/work-at-olist-data (CC BY-NC-SA 4.0)
"""
from __future__ import annotations

import sys
import urllib.request
from pathlib import Path

BASE = "https://raw.githubusercontent.com/olist/work-at-olist-data/master/datasets/"

FILES = {
    "olist_customers_dataset.csv": "olist_customers_dataset.csv",
    "olist_orders_dataset.csv": "olist_orders_dataset.csv",
    "olist_order_items_dataset.csv": "olist_order_items_dataset.csv",
    "olist_order_payments_dataset.csv": "olist_order_payments_dataset.csv",
    "olist_order_reviews_dataset.csv": "olist_order_reviews_dataset.csv",
    "olist_products_dataset.csv": "olist_products_dataset.csv",
    "olist_sellers_dataset.csv": "olist_sellers_dataset.csv",
    "product_category_name_translation.csv": "product_category_name_translation.csv",
}

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    for local, remote in FILES.items():
        dest = RAW / local
        if dest.exists() and dest.stat().st_size > 1000:
            print(f"skip  {local} (already present, {dest.stat().st_size/1e6:.1f} MB)")
            continue
        url = BASE + remote
        print(f"fetch {local} ...", end=" ", flush=True)
        try:
            urllib.request.urlretrieve(url, dest)
        except Exception as exc:  # noqa: BLE001
            print(f"FAILED: {exc}")
            sys.exit(1)
        print(f"{dest.stat().st_size/1e6:.1f} MB")

    print(f"\ndone -> {RAW}")


if __name__ == "__main__":
    main()
