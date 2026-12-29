"""Sales ETL: read two files, clean them, load them into SQLite."""
import sqlite3
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent


def extract():
    orders = pd.read_csv(HERE / "sales_orders.csv")
    products = pd.read_json(HERE / "products.json")
    return orders, products


def transform(orders, products):
    """Return (clean orders, rejected orders)."""
    orders = orders.drop_duplicates().copy()

    # The file mixes two date styles: 2025-08-01 and 01/08/2025 (day first)
    iso = pd.to_datetime(orders["order_date"], format="%Y-%m-%d", errors="coerce")
    dmy = pd.to_datetime(orders["order_date"], format="%d/%m/%Y", errors="coerce")
    orders["order_date"] = iso.fillna(dmy).dt.strftime("%Y-%m-%d")

    # " east " and "EAST" both become "East"
    orders["region"] = orders["region"].str.strip().str.title().fillna("Unknown")

    # A left join keeps orders whose product does not exist, so we can reject them
    data = orders.merge(products[["product_id", "price"]], on="product_id", how="left")
    data["reason"] = None
    data.loc[data["price"].isna(), "reason"] = "unknown product"
    data.loc[data["quantity"] <= 0, "reason"] = "invalid quantity"

    rejected = data[data["reason"].notna()].drop(columns="price")
    clean = data[data["reason"].isna()].drop(columns="reason").copy()
    clean["amount"] = clean["quantity"] * clean["price"]
    return clean.drop(columns="price"), rejected


def load(clean, products, db_path=HERE / "sales.db"):
    con = sqlite3.connect(db_path)
    # schema.sql drops and recreates the tables, so a second run is safe
    con.executescript((HERE / "schema.sql").read_text())
    products.to_sql("products", con, if_exists="append", index=False)
    clean.to_sql("orders", con, if_exists="append", index=False)
    con.commit()
    return con


def main():
    orders, products = extract()
    clean, rejected = transform(orders, products)
    rejected.to_csv(HERE / "rejected_rows.csv", index=False)
    con = load(clean, products)

    print("Rows read:    ", len(orders))
    print("Rows rejected:", len(rejected))
    print("Rows loaded:  ", len(clean))
    print("Total sales:  ", int(clean["amount"].sum()))
    print("\nTop 3 products in each region")
    print(pd.read_sql((HERE / "top_products.sql").read_text(), con).to_string(index=False))
    con.close()


if __name__ == "__main__":
    main()
