from database import Database


class AnalyticsController:

    def __init__(self):

        self.db = Database()

    # =======================================
    # KPI CARDS
    # =======================================

    def dashboard_stats(self):

        stats = {}

        row = self.db.fetchone(

            "SELECT COUNT(*) total FROM products"

        )

        stats["products"] = row["total"] or 0

        row = self.db.fetchone(

            "SELECT COUNT(*) total FROM suppliers"

        )

        stats["suppliers"] = row["total"] or 0

        row = self.db.fetchone(

            "SELECT COUNT(*) total FROM categories"

        )

        stats["categories"] = row["total"] or 0

        row = self.db.fetchone(

            """

            SELECT

            SUM(quantity*purchase_price) total

            FROM products

            """

        )

        stats["inventory_value"] = round(row["total"] or 0, 2)

        row = self.db.fetchone(

            """

            SELECT

            SUM(total_price) total

            FROM sales

            """

        )

        stats["sales"] = row["total"] or 0

        row = self.db.fetchone(
            """
            SELECT COUNT(*) total
            FROM products
            WHERE quantity <= minimum_stock
            """
        )

        stats["low_stock"] = row["total"] or 0

        return stats

    # =======================================
    # MONTHLY SALES
    # =======================================

    def monthly_sales(self):

        return self.db.fetchall(

            """

            SELECT

            strftime('%Y-%m',created_at) month,

            SUM(total_price) total

            FROM sales

            GROUP BY month

            ORDER BY month

            """

        )

    def category_distribution(self):

        return self.db.fetchall(
            """
            SELECT

                c.name,

                COUNT(p.id) total

            FROM categories c

            LEFT JOIN products p
            ON p.category_id = c.id

            GROUP BY c.id

            ORDER BY total DESC
            """
        )

    def stock_value_by_category(self):

        return self.db.fetchall(
            """
            SELECT

                c.name,

                SUM(
                   p.quantity *
                   p.purchase_price
                ) value

            FROM products p

            JOIN categories c
            ON p.category_id = c.id

            GROUP BY c.id

            ORDER BY value DESC
            """
        )
    

    # =======================================
    # TOP PRODUCTS
    # =======================================

    def top_products(self):

        return self.db.fetchall(

            """

            SELECT

                p.name,

                SUM(s.quantity) sold

            FROM sales s

            JOIN products p

            ON p.id=s.product_id

            GROUP BY p.id

            ORDER BY sold DESC

            LIMIT 5

            """

        )

    # =======================================
    # LOW STOCK
    # =======================================

    def low_stock(self):

        return self.db.fetchall(

            """

            SELECT

                name,

                quantity

            FROM products

            WHERE quantity<=minimum_stock

            ORDER BY quantity

            """

        )

    # =======================================

    def close(self):

        self.db.close()