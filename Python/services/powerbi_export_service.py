"""
Power BI CSV export service.

Whenever inventory or sales data changes anywhere in the app, this
writes a flat, denormalized set of CSV files to the project-level
Exports/PowerBI/ folder that Power BI (or Excel, or any other BI
tool) can connect to directly as a data source - no dashboards are
built here, just clean, always current data.

Subscribed once at app startup (see app.py) to the event bus's
DATA_CHANGED event, so these files stay synchronized automatically -
nothing else in the app needs to remember to call this.
"""

import csv

from database import Database
from utils.helpers import resolve_powerbi_dir


def _write_csv(filename, rows, headers):

    powerbi_dir = resolve_powerbi_dir()

    path = powerbi_dir / filename

    with open(path, "w", newline="", encoding="utf-8") as f:

        writer = csv.writer(f)
        writer.writerow(headers)

        for row in rows:
            writer.writerow([row[h] for h in headers])

    return path


def export_all():
    """
    Regenerates every Power BI CSV from the current database state.
    Safe to call often - each file is fully rewritten (not appended),
    so there's never a risk of duplicate or stale rows.
    """

    db = Database()

    try:

        categories = db.fetchall(
            "SELECT id, name, description, active FROM categories"
        )
        _write_csv(
            "Categories.csv",
            categories,
            ["id", "name", "description", "active"]
        )

        suppliers = db.fetchall(
            "SELECT id, company, contact_person, phone, email, address, active FROM suppliers"
        )
        _write_csv(
            "Suppliers.csv",
            suppliers,
            ["id", "company", "contact_person", "phone", "email", "address", "active"]
        )

        products = db.fetchall(
            """
            SELECT
                id, sku, barcode, rfid_uid, name, brand,
                category_id, supplier_id,
                purchase_price, selling_price,
                quantity, minimum_stock,
                unit, location, active
            FROM products
            """
        )
        _write_csv(
            "Products.csv",
            products,
            [
                "id", "sku", "barcode", "rfid_uid", "name", "brand",
                "category_id", "supplier_id",
                "purchase_price", "selling_price",
                "quantity", "minimum_stock",
                "unit", "location", "active"
            ]
        )

        sales = db.fetchall(
            """
            SELECT
                id, invoice_no, product_id, quantity,
                unit_price, total_price, payment_method,
                cashier, created_at
            FROM sales
            """
        )
        _write_csv(
            "Sales.csv",
            sales,
            [
                "id", "invoice_no", "product_id", "quantity",
                "unit_price", "total_price", "payment_method",
                "cashier", "created_at"
            ]
        )

        inventory = db.fetchall(
            """
            SELECT
                id, product_id, transaction_type, quantity,
                previous_quantity, new_quantity,
                remarks, created_by, created_at
            FROM inventory_transactions
            """
        )
        _write_csv(
            "Inventory.csv",
            inventory,
            [
                "id", "product_id", "transaction_type", "quantity",
                "previous_quantity", "new_quantity",
                "remarks", "created_by", "created_at"
            ]
        )

        _write_manifest()

    finally:
        db.close()


def _write_manifest():
    """
    Writes a plain-text manifest describing the export folder - what
    each file contains, how they relate to each other (for setting up
    Power BI relationships), and when this export last ran.
    """

    from datetime import datetime

    powerbi_dir = resolve_powerbi_dir()

    manifest_path = powerbi_dir / "README.txt"

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    content = f"""Khaata IQ - Power BI Data Export
=====================================
Last refreshed: {timestamp}

These CSV files are regenerated automatically every time inventory
or sales data changes in Khaata IQ - connect Power BI directly to this
folder as a "Folder" or individual "Text/CSV" data source and refresh
to pick up the latest data. Nothing here is a dashboard; it's just
clean source data.

Files & relationships
----------------------
Categories.csv   (id, name, description, active)
Suppliers.csv    (id, company, contact_person, phone, email, address, active)

Products.csv     (id, sku, barcode, rfid_uid, name, brand,
                   category_id -> Categories.id,
                   supplier_id -> Suppliers.id,
                   purchase_price, selling_price, quantity,
                   minimum_stock, unit, location, active)

Sales.csv        (id, invoice_no, product_id -> Products.id,
                   quantity, unit_price, total_price,
                   payment_method, cashier, created_at)

Inventory.csv    (id, product_id -> Products.id, transaction_type
                   [IN/OUT], quantity, previous_quantity,
                   new_quantity, remarks, created_by, created_at)

Suggested relationships in Power BI
------------------------------------
Products.category_id  -> Categories.id   (many-to-one)
Products.supplier_id  -> Suppliers.id    (many-to-one)
Sales.product_id      -> Products.id     (many-to-one)
Inventory.product_id  -> Products.id     (many-to-one)
"""

    with open(manifest_path, "w", encoding="utf-8") as f:
        f.write(content)


def on_data_changed(*args, **kwargs):
    """Event bus handler - swallow errors so a Power BI export hiccup
    (e.g. the Exports folder momentarily locked by Excel/Power BI having a file
    open) never interrupts the actual user-facing action that
    triggered it."""

    try:
        export_all()
    except Exception as error:
        print(f"[powerbi_export] export failed: {error}")
