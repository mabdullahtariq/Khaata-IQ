from database import Database
from models.supplier import Supplier


class SupplierController:

    def __init__(self):

        self.db = Database()

    # -------------------------------

    def add(self, supplier: Supplier):

        self.db.execute(

            """

            INSERT INTO suppliers(

                company,

                contact_person,

                phone,

                email,

                address,

                active

            )

            VALUES(?,?,?,?,?,?)

            """,

            (

                supplier.company,

                supplier.contact_person,

                supplier.phone,

                supplier.email,

                supplier.address,

                int(supplier.active)

            )

        )

    # -------------------------------

    def update(self, supplier):

        self.db.execute(

            """

            UPDATE suppliers

            SET

            company=?,

            contact_person=?,

            phone=?,

            email=?,

            address=?,

            active=?

            WHERE id=?

            """,

            (

                supplier.company,

                supplier.contact_person,

                supplier.phone,

                supplier.email,

                supplier.address,

                int(supplier.active),

                supplier.id

            )

        )

    # -------------------------------

    def delete(self, supplier_id):

        self.db.execute(

            """

            DELETE FROM suppliers

            WHERE id=?

            """,

            (supplier_id,)

        )

    # -------------------------------

    def get(self, supplier_id):

        row = self.db.fetchone(

            """

            SELECT *

            FROM suppliers

            WHERE id=?

            """,

            (supplier_id,)

        )

        return Supplier.from_row(row)

    # -------------------------------

    def all(self):

        rows = self.db.fetchall(

            """

            SELECT *

            FROM suppliers

            ORDER BY company

            """

        )

        return [

            Supplier.from_row(r)

            for r in rows

        ]

    # -------------------------------

    def search(self, keyword):

        keyword = f"%{keyword}%"

        rows = self.db.fetchall(

            """

            SELECT *

            FROM suppliers

            WHERE

            company LIKE ?

            OR

            contact_person LIKE ?

            OR

            phone LIKE ?

            OR

            email LIKE ?

            ORDER BY company

            """,

            (

                keyword,

                keyword,

                keyword,

                keyword

            )

        )

        return [

            Supplier.from_row(r)

            for r in rows

        ]

    # -------------------------------

    def total(self):

        row = self.db.fetchone(

            """

            SELECT COUNT(*) total

            FROM suppliers

            """

        )

        return row["total"]

    # -------------------------------

    def close(self):

        self.db.close()