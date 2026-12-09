import uuid

from database import Database
from controllers.inventory_controller import InventoryController
from utils import events


class SalesController:

    def __init__(self):

        self.db = Database()

        self.inventory = InventoryController()

    # --------------------------------------

    def invoice_number(self):

     while True:

        invoice = "INV-" + uuid.uuid4().hex[:8].upper()

        exists = self.db.fetchone(
          """
          SELECT id
          FROM sales
          WHERE invoice_no=?
          """,
          (invoice,)
        )

        if exists is None:
         return invoice

    # --------------------------------------

    def sell(

        self,

        product,

        quantity,

        payment="Cash",

        cashier="Admin",

        invoice_no=None

    ):
        if quantity <= 0:
         raise ValueError("Quantity must be greater than zero.")

        if product.quantity < quantity:
         raise ValueError("Not enough stock.")

        price = product.selling_price or 0

        total = quantity * price

        invoice = invoice_no or self.invoice_number()

        self.db.execute(

            """

            INSERT INTO sales(

                invoice_no,

                product_id,

                quantity,

                unit_price,

                total_price,

                payment_method,

                cashier,
                created_at

            )

            VALUES(

                ?,?,?,?,?,?,?,
                datetime('now','localtime')

            )

            """,

            (

                invoice,

                product.id,

                quantity,

                product.selling_price,

                total,

                payment,

                cashier

            )

        )

        try:

            self.inventory.stock_out(

                product.id,

                quantity,

                f"Invoice {invoice}",

                cashier

            )

        except Exception:

            # stock_out runs on a separate DB connection, so it can't
            # share one atomic transaction with the INSERT above. If it
            # fails, remove the sale we just recorded instead of
            # leaving a sale on record with no matching stock deduction.
            self.db.execute(
                "DELETE FROM sales WHERE invoice_no=?",
                (invoice,)
            )

            raise

        events.emit(events.SALE_COMPLETED, invoice=invoice)
        events.emit(events.DATA_CHANGED)

        return invoice

    # --------------------------------------

    def today_sales(self):

        row = self.db.fetchone(

            """

            SELECT

            SUM(total_price) total

            FROM sales

            WHERE DATE(created_at)=DATE('now','localtime')

            """

        )

        return row["total"] or 0

    # --------------------------------------

    def total_sales(self):

        row = self.db.fetchone(

            """

            SELECT

            SUM(total_price) total

            FROM sales

            """

        )

        return row["total"] or 0

    # --------------------------------------

    def recent_sales(self):

        return self.db.fetchall(

            """

            SELECT

                s.*,

                p.name

            FROM sales s

            JOIN products p

            ON s.product_id=p.id

            ORDER BY created_at DESC

            LIMIT 100

            """

        )

    # --------------------------------------

    def close(self):

        self.inventory.close()

        self.db.close()