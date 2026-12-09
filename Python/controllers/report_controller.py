from database import Database


class ReportController:

    def __init__(self):

        self.db = Database()

    # ==========================================
    # SALES REPORT
    # ==========================================

    def sales_report(

        self,

        start_date,

        end_date

    ):
        if not start_date or not end_date:
            raise ValueError("Start date and end date are required.")

        return self.db.fetchall(

            """

            SELECT

                s.invoice_no,

                p.name,

                s.quantity,

                s.unit_price,

                s.total_price,

                s.payment_method,

                s.cashier,

                s.created_at

            FROM sales s

            JOIN products p

            ON p.id=s.product_id

            WHERE DATE(s.created_at)

            BETWEEN

            DATE(?)

            AND

            DATE(?)

            ORDER BY s.created_at DESC

            """,

            (

                start_date,

                end_date

            )

        )

    def sales_summary(self, start_date, end_date):

        row = self.db.fetchone(
            """
            SELECT
                COUNT(*) AS invoices,
                SUM(quantity) AS items,
                SUM(total_price) AS revenue
            FROM sales
            WHERE DATE(created_at)
            BETWEEN DATE(?)
            AND DATE(?)
            """,
            (
                start_date,
                end_date
            )
       )

        return {
            "invoices": row["invoices"] or 0,
            "items": row["items"] or 0,
            "revenue": row["revenue"] or 0
        }

    # ==========================================
    # INVENTORY REPORT
    # ==========================================

    def inventory_report(self):

        return self.db.fetchall(

            """

            SELECT

                p.sku,

                p.name,

                p.brand,

                c.name AS category,

                quantity,

                purchase_price,

                selling_price,

                quantity*purchase_price value

            FROM products p
            LEFT JOIN categories c
            ON p.category_id=c.id

            ORDER BY p.name

            """

        )

    # ==========================================
    # LOW STOCK
    # ==========================================

    def low_stock(self):

        return self.db.fetchall(

            """

            SELECT

                p.sku,

                p.name,

                s.company,

                p.quantity,

                p.minimum_stock

            FROM products p

            LEFT JOIN suppliers s
            ON p.supplier_id = s.id

            WHERE p.quantity <= p.minimum_stock

            ORDER BY p.quantity

            """

        )

    # ==========================================
    # CLOSE
    # ==========================================

    def close(self):

        self.db.close()