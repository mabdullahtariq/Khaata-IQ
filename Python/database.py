import sqlite3
import bcrypt
from contextlib import contextmanager

from config import (
    DATABASE_PATH,
    DEFAULT_ADMIN_USERNAME,
    DEFAULT_ADMIN_PASSWORD
)


class Database:

    def __init__(self):

        self.conn = sqlite3.connect(
                        DATABASE_PATH,
                        check_same_thread=False
                    )

        self.conn.row_factory = sqlite3.Row

        # WAL mode lets readers and writers coexist without blocking
        # each other - important here since the RFID background thread
        # and the UI thread can both touch the database. busy_timeout
        # makes SQLite retry for a bit instead of immediately raising
        # "database is locked" on a rare write/write collision.
        self.conn.execute("PRAGMA journal_mode=WAL")
        self.conn.execute("PRAGMA busy_timeout=5000")
        self.conn.execute("PRAGMA synchronous=NORMAL")

        self.cursor = self.conn.cursor()

        # When True (inside a `with db.transaction():` block), execute()
        # skips its per-statement commit so several statements can be
        # committed together as one atomic unit.
        self._in_transaction = False

    def execute(self, query, params=()):

        try:
            self.cursor.execute(query, params)

            if not self._in_transaction:
                self.conn.commit()

        except sqlite3.Error:
            self.conn.rollback()
            raise

    def executemany(self, query, params):

        try:
            self.cursor.executemany(query, params)

            if not self._in_transaction:
                self.conn.commit()

        except sqlite3.Error:
            self.conn.rollback()
            raise

    def fetchone(self, query, params=()):

        self.cursor.execute(query, params)

        return self.cursor.fetchone()

    def fetchall(self, query, params=()):

        self.cursor.execute(query, params)

        return self.cursor.fetchall()

    @contextmanager
    def transaction(self):
        """
        Groups several execute() calls into one atomic commit instead
        of committing after each statement individually. If any
        statement inside the block raises, everything written so far
        in the block is rolled back, so related writes (e.g. adjusting
        product quantity and logging the inventory transaction) can
        never end up half-applied.

        Usage:
            with db.transaction():
                db.execute("UPDATE products SET quantity=? WHERE id=?", (...))
                db.execute("INSERT INTO inventory_transactions(...) VALUES(...)", (...))
        """

        self._in_transaction = True

        try:
            yield self
            self.conn.commit()

        except Exception:
            self.conn.rollback()
            raise

        finally:
            self._in_transaction = False

    def close(self):

        try:
            self.conn.close()
        except sqlite3.Error:
            pass


def initialize_database():

    db = Database()

    db.execute("""

    CREATE TABLE IF NOT EXISTS users(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        username TEXT UNIQUE,

        password TEXT,

        full_name TEXT,

        role TEXT,

        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

    )

    """)

    db.execute("""

    CREATE TABLE IF NOT EXISTS categories(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        name TEXT UNIQUE,

        description TEXT,

        active INTEGER DEFAULT 1

    )

    """)

    db.execute("""

    CREATE TABLE IF NOT EXISTS suppliers(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        company TEXT,

        contact_person TEXT,

        phone TEXT,

        email TEXT,

        address TEXT,

        active INTEGER DEFAULT 1

    )

    """)

    db.execute("""

    CREATE TABLE IF NOT EXISTS products(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        rfid_uid TEXT UNIQUE,

        sku TEXT UNIQUE,

        barcode TEXT,

        name TEXT,

        brand TEXT,

        description TEXT,

        category_id INTEGER,

        supplier_id INTEGER,

        purchase_price REAL DEFAULT 0,

        selling_price REAL DEFAULT 0,

        quantity INTEGER DEFAULT 0,

        minimum_stock INTEGER DEFAULT 5,

        unit TEXT DEFAULT 'pcs',

        location TEXT,

        image_path TEXT,

        active INTEGER DEFAULT 1,

        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

        FOREIGN KEY(category_id) REFERENCES categories(id),

        FOREIGN KEY(supplier_id) REFERENCES suppliers(id)

    )
    """)

    db.execute("""

    CREATE TABLE IF NOT EXISTS sales(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        invoice_no TEXT,

        product_id INTEGER,

        quantity INTEGER,

        unit_price REAL,

        total_price REAL,

        payment_method TEXT,

        cashier TEXT,

        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

        FOREIGN KEY(product_id)
        REFERENCES products(id)

    )

    """)

    db.execute("""

    CREATE TABLE IF NOT EXISTS inventory_transactions(

       id INTEGER PRIMARY KEY AUTOINCREMENT,

       product_id INTEGER,

       transaction_type TEXT,

       quantity INTEGER,

       previous_quantity INTEGER,

       new_quantity INTEGER,

       remarks TEXT,

       created_by TEXT,

       created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

       FOREIGN KEY(product_id)
       REFERENCES products(id)

    )


    """)

    db.execute("""

    CREATE TABLE IF NOT EXISTS rfid_logs(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        uid TEXT,

        action TEXT,

        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

    )

    """)

    db.execute("""

    CREATE TABLE IF NOT EXISTS settings(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        key TEXT UNIQUE,

        value TEXT

    )

    """)

    admin = db.fetchone(

        "SELECT * FROM users WHERE username=?",

        (DEFAULT_ADMIN_USERNAME,)

    )

    if admin is None:

        hashed = bcrypt.hashpw(

            DEFAULT_ADMIN_PASSWORD.encode(),

            bcrypt.gensalt()

        ).decode()

        db.execute("""

        INSERT INTO users(

            username,

            password,

            full_name,

            role

        )

        VALUES(?,?,?,?)

        """,

        (

            DEFAULT_ADMIN_USERNAME,

            hashed,

            "Administrator",

            "Admin"

        )

        )

    db.execute("""
    CREATE INDEX IF NOT EXISTS idx_product_rfid
    ON products(rfid_uid)
    """)

    db.execute("""
    CREATE INDEX IF NOT EXISTS idx_product_sku
    ON products(sku)
    """)

    db.execute("""
    CREATE INDEX IF NOT EXISTS idx_sales_invoice
    ON sales(invoice_no)
    """)

    db.execute("""
    CREATE INDEX IF NOT EXISTS idx_inventory_product
    ON inventory_transactions(product_id)
    """)    

    db.close()