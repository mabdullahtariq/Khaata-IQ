from database import Database
from models.product import Product
from utils import events


class InventoryController:

    def __init__(self):

        self.db = Database()

    # ===================================================
    # STOCK IN
    # ===================================================

    def stock_in(

        self,

        product_id,

        quantity,

        remarks="",

        user="Admin"

    ):

        product = self.db.fetchone(
           """
           SELECT quantity
           FROM products
           WHERE id=?
           """,
           (product_id,)
        )

        if product is None:
         raise ValueError("Product not found.")

        previous = product["quantity"] or 0

        new = previous + quantity

        with self.db.transaction():

            self.db.execute(

                """

                UPDATE products

                SET quantity=?

                WHERE id=?

                """,

                (

                    new,

                    product_id

                )

            )

            self.db.execute(

                """

                INSERT INTO inventory_transactions(

                    product_id,

                    transaction_type,

                    quantity,

                    previous_quantity,

                    new_quantity,

                    remarks,

                    created_by,
                    created_at

                )

                VALUES(

                    ?,?,?,?,?,?,?,
                    datetime('now','localtime')

                )

                """,

                (

                    product_id,

                    "IN",

                    quantity,

                    previous,

                    new,

                    remarks,

                    user

                )

            )

        events.emit(events.STOCK_CHANGED)
        events.emit(events.DATA_CHANGED)

    # ===================================================
    # STOCK OUT
    # ===================================================

    def stock_out(

        self,

        product_id,

        quantity,

        remarks="",

        user="Admin"

    ):

        product = self.db.fetchone(

            """

            SELECT quantity

            FROM products

            WHERE id=?

            """,

            (product_id,)

        )

        if product is None:
          raise ValueError("Product not found.")

        previous = product["quantity"] or 0

        if previous < quantity:

            raise ValueError(

                "Insufficient stock."

            )

        new = previous - quantity

        with self.db.transaction():

            self.db.execute(

                """

                UPDATE products

                SET quantity=?

                WHERE id=?

                """,

                (

                    new,

                    product_id

                )

            )

            self.db.execute(

                """

                INSERT INTO inventory_transactions(

                    product_id,

                    transaction_type,

                    quantity,

                    previous_quantity,

                    new_quantity,

                    remarks,

                    created_by,
                    created_at

                )

                VALUES(

                    ?,?,?,?,?,?,?,
                    datetime('now','localtime')

                )

                """,

                (

                    product_id,

                    "OUT",

                    quantity,

                    previous,

                    new,

                    remarks,

                    user

                )

            )

        events.emit(events.STOCK_CHANGED)
        events.emit(events.DATA_CHANGED)

    # ===================================================
    # GET TRANSACTION HISTORY
    # ===================================================

    def get_transactions(self, limit=None):

        query = """

        SELECT

            t.*,

            p.name AS product_name,

            p.sku

        FROM inventory_transactions t

        LEFT JOIN products p

        ON p.id=t.product_id

        ORDER BY t.created_at DESC, t.id DESC

        """

        if limit:

         query += " LIMIT ?"

         return self.db.fetchall(
          query,
         (limit,)
         )

        return self.db.fetchall(query)


    # ===================================================
    # PRODUCT HISTORY
    # ===================================================

    def get_product_history(self, product_id):

        return self.db.fetchall(

            """

            SELECT *

            FROM inventory_transactions

            WHERE product_id=?

            ORDER BY created_at DESC, id DESC

            """,

            (product_id,)

        )

    # ===================================================
    # LOW STOCK
    # ===================================================

    def low_stock_products(self):

        rows = self.db.fetchall(

            """

            SELECT *

            FROM products

            WHERE quantity<=minimum_stock

            ORDER BY quantity ASC

            """

        )

        return [Product.from_row(row) for row in rows]

    # ===================================================
    # INVENTORY SUMMARY
    # ===================================================

    def total_inventory_value(self):

        row = self.db.fetchone(

            """

            SELECT

            SUM(quantity*purchase_price) value

            FROM products

            """

        )

        if row["value"] is None:

            return 0

        return round(row["value"], 2)

    def total_products(self):

        row = self.db.fetchone(

            """

            SELECT COUNT(*) total

            FROM products

            """

        )

        return row["total"]

    def total_stock(self):

        row = self.db.fetchone(

            """

            SELECT SUM(quantity) qty

            FROM products

            """

        )

        return row["qty"] or 0

    # ===================================================
    # RFID
    # ===================================================

    def product_by_rfid(self, uid):

        row = self.db.fetchone(
           """
           SELECT *
           FROM products
           WHERE rfid_uid=?
           """,
           (uid,)
        )

        return Product.from_row(row)

    # ===================================================
    # RECENT ACTIVITY
    # ===================================================

    def recent_activity(self):

        return self.get_transactions(limit=10)

    # ===================================================
    # CLOSE
    # ===================================================

    def close(self):

        self.db.close()    