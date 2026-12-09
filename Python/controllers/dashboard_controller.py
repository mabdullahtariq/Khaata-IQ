from database import Database


class DashboardController:

    def __init__(self):
        self.db = Database()

    def total_products(self):
        row = self.db.fetchone(
            """
            SELECT COUNT(*) AS total
            FROM products
            """
        )
        return row["total"] if row else 0

    def total_categories(self):
        row = self.db.fetchone(
            """
            SELECT COUNT(*) AS total
            FROM categories
            """
        )
        return row["total"] if row else 0

    def total_suppliers(self):
        row = self.db.fetchone(
            """
            SELECT COUNT(*) AS total
            FROM suppliers
            """
        )
        return row["total"] if row else 0

    def low_stock(self):
        row = self.db.fetchone(
            """
            SELECT COUNT(*) AS total
            FROM products
            WHERE quantity <= minimum_stock
            """
        )
        return row["total"] if row else 0

    def inventory_value(self):
        row = self.db.fetchone(
            """
            SELECT
                SUM(quantity * purchase_price) AS value
            FROM products
            """
        )

        if not row or row["value"] is None:
            return 0.0

        return round(float(row["value"]), 2)

    # -----------------------------
    # Dashboard Extras
    # -----------------------------

    def recent_products(self, limit=5):
        return self.db.fetchall(
            """
            SELECT
                name,
                quantity,
                selling_price
            FROM products
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,)
        )

    def recent_inventory_logs(self, limit=10):
        try:
            return self.db.fetchall(
                """
                SELECT *
                FROM inventory_transactions
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,)
            )
        except Exception:
            return []

    def revenue_today(self):
        row = self.db.fetchone(
            """
            SELECT SUM(total_price) AS total
            FROM sales
            WHERE date(created_at) = date('now', 'localtime')
            """
        )

        if not row or row["total"] is None:
            return 0.0

        return round(float(row["total"]), 2)

    def orders_today(self):
        row = self.db.fetchone(
            """
            SELECT COUNT(DISTINCT invoice_no) AS total
            FROM sales
            WHERE date(created_at) = date('now', 'localtime')
            """
        )
        return row["total"] if row else 0

    def recent_activity(self, limit=6):
        try:
            return self.db.fetchall(
                """
                SELECT
                    t.transaction_type,
                    t.quantity,
                    t.created_at,
                    t.created_by,
                    p.name AS product_name
                FROM inventory_transactions t
                LEFT JOIN products p
                    ON p.id = t.product_id
                ORDER BY t.id DESC
                LIMIT ?
                """,
                (limit,)
            )
        except Exception:
            return []

    def close(self):
        self.db.close()