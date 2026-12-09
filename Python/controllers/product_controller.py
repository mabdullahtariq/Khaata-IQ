from database import Database
from models.product import Product
from utils import events


class ProductController:

    def __init__(self):

        self.db = Database()

    # =====================================================
    # VALIDATION HELPERS
    # =====================================================

    def _check_unique_sku(self, sku, exclude_id=None):

        if not sku:
            return

        row = self.db.fetchone(
            "SELECT id FROM products WHERE sku=?",
            (sku,)
        )

        if row and row["id"] != exclude_id:
            raise ValueError(f"SKU '{sku}' is already used by another product.")

    def _check_unique_barcode(self, barcode, exclude_id=None):

        # barcode has no UNIQUE constraint at the database level, so
        # this application-level check is the only thing preventing
        # two products from sharing one. Blank barcodes are allowed
        # to repeat (many products may simply have none).
        if not barcode:
            return

        row = self.db.fetchone(
            "SELECT id FROM products WHERE barcode=?",
            (barcode,)
        )

        if row and row["id"] != exclude_id:
            raise ValueError(f"Barcode '{barcode}' is already used by another product.")

    def _check_unique_rfid(self, rfid_uid, exclude_id=None):

        if not rfid_uid:
            return

        row = self.db.fetchone(
            "SELECT id FROM products WHERE rfid_uid=?",
            (rfid_uid,)
        )

        if row and row["id"] != exclude_id:
            raise ValueError(f"RFID tag '{rfid_uid}' is already assigned to another product.")

    def generate_sku(self):
        """
        Produces a short, human-readable SKU (e.g. "SKU-4F82A1") for
        products saved with the SKU field left blank. Retries on the
        astronomically unlikely chance of a collision.
        """

        import uuid

        for _ in range(10):

            candidate = f"SKU-{uuid.uuid4().hex[:6].upper()}"

            exists = self.db.fetchone(
                "SELECT id FROM products WHERE sku=?",
                (candidate,)
            )

            if not exists:
                return candidate

        # Practically unreachable, but guarantees a return value.
        return f"SKU-{uuid.uuid4().hex[:10].upper()}"

    # =====================================================
    # CREATE
    # =====================================================

    def add_product(self, product: Product):

        self._check_unique_sku(product.sku)
        self._check_unique_barcode(product.barcode)
        self._check_unique_rfid(product.rfid_uid)

        query = """
        INSERT INTO products (

            rfid_uid,
            sku,
            barcode,
            name,
            brand,
            description,

            category_id,
            supplier_id,

            purchase_price,
            selling_price,

            quantity,
            minimum_stock,

            unit,
            location,

            image_path,
            active

        )

        VALUES(

            ?,?,?,?,?,?,
            ?,?,
            ?,?,
            ?,?,
            ?,?,
            ?,?

        )
        """

        self.db.execute(

            query,

            (

                product.rfid_uid or None,

                product.sku,

                product.barcode,

                product.name,

                product.brand,

                product.description,

                product.category_id,

                product.supplier_id,

                product.purchase_price,

                product.selling_price,

                product.quantity,

                product.minimum_stock,

                product.unit,

                product.location,

                product.image_path,

                int(product.active)

            )

        )

        events.emit(events.DATA_CHANGED)

    # =====================================================
    # UPDATE
    # =====================================================

    def update_product(self, product: Product):

        self._check_unique_sku(product.sku, exclude_id=product.id)
        self._check_unique_barcode(product.barcode, exclude_id=product.id)
        self._check_unique_rfid(product.rfid_uid, exclude_id=product.id)

        query = """

        UPDATE products

        SET

        rfid_uid=?,

        sku=?,

        barcode=?,

        name=?,

        brand=?,

        description=?,

        category_id=?,

        supplier_id=?,

        purchase_price=?,

        selling_price=?,

        quantity=?,

        minimum_stock=?,

        unit=?,

        location=?,

        image_path=?,

        active=?,

        updated_at=CURRENT_TIMESTAMP

        WHERE id=?

        """

        self.db.execute(

            query,

            (

                product.rfid_uid or None,

                product.sku,

                product.barcode,

                product.name,

                product.brand,

                product.description,

                product.category_id,

                product.supplier_id,

                product.purchase_price,

                product.selling_price,

                product.quantity,

                product.minimum_stock,

                product.unit,

                product.location,

                product.image_path,

                int(product.active),

                product.id

            )

        )

        events.emit(events.DATA_CHANGED)

    # =====================================================
    # DELETE
    # =====================================================

    def delete_product(self, product_id: int):

        history = self.db.fetchone(
            """
            SELECT
                (SELECT COUNT(*) FROM sales WHERE product_id=?) AS sales,
                (SELECT COUNT(*) FROM inventory_transactions
                 WHERE product_id=?) AS stock_moves
            """,
            (product_id, product_id)
        )

        if history["sales"] or history["stock_moves"]:
            raise ValueError(
                "This product has sales or stock history and cannot be "
                "deleted - removing it would drop those records from "
                "your reports."
            )

        self.db.execute(

            "DELETE FROM products WHERE id=?",

            (product_id,)

        )

        events.emit(events.DATA_CHANGED)

    # =====================================================
    # GET ONE
    # =====================================================
    
    def get_product(self, product_id):

        row = self.db.fetchone(
            """
            SELECT
                p.*,
                c.name AS category_name,
                s.company AS supplier_name
            FROM products p
            LEFT JOIN categories c
            ON p.category_id = c.id
            LEFT JOIN suppliers s
            ON p.supplier_id = s.id
            WHERE p.id = ?
            """,
            (product_id,)
        )

        return Product.from_row(row)



    # =====================================================
    # RFID
    # =====================================================

    def get_by_rfid(self, uid: str):

        row = self.db.fetchone(

            """

            SELECT *

            FROM products

            WHERE rfid_uid=?

            """,

            (uid,)

        )

        return Product.from_row(row)

    # =====================================================
    # SKU
    # =====================================================

    def get_by_sku(self, sku):

        row = self.db.fetchone(

            """

            SELECT *

            FROM products

            WHERE sku=?

            """,

            (sku,)

        )

        return Product.from_row(row)

    # =====================================================
    # ALL
    # =====================================================


    def get_all_products(self):

        rows = self.db.fetchall(
            """
            SELECT
                p.*,
                c.name AS category_name,
                s.company AS supplier_name

            FROM products p

            LEFT JOIN categories c
                ON p.category_id = c.id

            LEFT JOIN suppliers s
                ON p.supplier_id = s.id

            ORDER BY p.id DESC
            """
        )

        return [Product.from_row(row) for row in rows]

    # =====================================================
    # SEARCH
    # =====================================================

    def search(self, keyword):

        keyword = f"%{keyword}%"

        rows = self.db.fetchall(
            """
            SELECT
                p.*,
                c.name AS category_name,
                s.company AS supplier_name

            FROM products p

            LEFT JOIN categories c
                ON p.category_id=c.id

            LEFT JOIN suppliers s
                ON p.supplier_id=s.id

            WHERE

                p.name LIKE ?

                OR p.sku LIKE ?

                OR p.brand LIKE ?

                OR c.name LIKE ?

                OR s.company LIKE ?

            ORDER BY p.name
            """,

            (
                keyword,
                keyword,
                keyword,
                keyword,
                keyword
            )
        )

        return [Product.from_row(row) for row in rows]

    # =====================================================
    # LOW STOCK
    # =====================================================

    def low_stock_products(self):

        return self.db.fetchall(
            """
            SELECT
                p.*,
                c.name AS category_name,
                s.company AS supplier_name
            FROM products p
            LEFT JOIN categories c
                ON p.category_id=c.id
            LEFT JOIN suppliers s
                ON p.supplier_id=s.id
            WHERE p.quantity<=p.minimum_stock
            ORDER BY p.quantity ASC
            """
        )
    

    # =====================================================
    # DASHBOARD
    # =====================================================

    def total_products(self):

        row = self.db.fetchone(

            """

            SELECT COUNT(*) total

            FROM products

            """

        )

        return row["total"]

    def inventory_value(self):

        row = self.db.fetchone(

            """

            SELECT

            SUM(

                purchase_price*quantity

            ) value

            FROM products

            """

        )

        if row["value"] is None:

            return 0

        return round(

            row["value"],

            2

        )

    def expected_revenue(self):

        row = self.db.fetchone(

            """

            SELECT

            SUM(

                selling_price*quantity

            ) revenue

            FROM products

            """

        )

        if row["revenue"] is None:

            return 0

        return round(

            row["revenue"],

            2

        )

    def expected_profit(self):

        return round(

            self.expected_revenue()

            -

            self.inventory_value(),

            2

        )

    # =====================================================
    # VALIDATION
    # =====================================================

    def product_statistics(self):

        row = self.db.fetchone(
            """
            SELECT
                COUNT(*) AS total_products,
                SUM(quantity) AS total_stock,
                SUM(quantity*purchase_price) AS inventory_value,
                SUM(quantity*selling_price) AS selling_value
            FROM products
            """
        )

        return {
            "products": row["total_products"] or 0,
            "stock": row["total_stock"] or 0,
            "inventory": row["inventory_value"] or 0,
            "selling": row["selling_value"] or 0
        }



    def category_list(self):

        return self.db.fetchall(
            """
            SELECT id,name
            FROM categories
            ORDER BY name
            """
        )


    def supplier_list(self):

        return self.db.fetchall(
            """
            SELECT id,company
            FROM suppliers
            ORDER BY company
            """
        )


    def update_quantity(self, product_id, qty):

        self.db.execute(
            """
            UPDATE products
            SET quantity=?
            WHERE id=?
            """,
            (
                qty,
                product_id
            )
        )


    def total_stock_value(self):

        row = self.db.fetchone(
            """
            SELECT
                SUM(quantity*purchase_price) value
            FROM products
            """
        )

        return row["value"] or 0


    def total_items(self):

        row = self.db.fetchone(
            """
            SELECT
                SUM(quantity) qty
            FROM products
            """
        )

        return row["qty"] or 0
     
    # =====================================================
    # CLOSE
    # =====================================================

    def close(self):

        self.db.close()