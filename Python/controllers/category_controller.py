from database import Database
from models.category import Category


class CategoryController:

    def __init__(self):

        self.db = Database()

    # -----------------------------------

    def add(self, category: Category):

        self.db.execute(

            """

            INSERT INTO categories(

                name,

                description,

                active

            )

            VALUES(?,?,?)

            """,

            (

                category.name,

                category.description,

                int(category.active)

            )

        )

    # -----------------------------------

    def update(self, category: Category):

        self.db.execute(

            """

            UPDATE categories

            SET

            name=?,

            description=?,

            active=?

            WHERE id=?

            """,

            (

                category.name,

                category.description,

                int(category.active),

                category.id

            )

        )

    # -----------------------------------

    def delete(self, category_id):

        self.db.execute(

            """

            DELETE FROM categories

            WHERE id=?

            """,

            (category_id,)

        )

    # -----------------------------------

    def get(self, category_id):

        row = self.db.fetchone(

            """

            SELECT *

            FROM categories

            WHERE id=?

            """,

            (category_id,)

        )

        return Category.from_row(row)

    # -----------------------------------

    def all(self):

        rows = self.db.fetchall(

            """

            SELECT *

            FROM categories

            ORDER BY name

            """

        )

        return [

            Category.from_row(r)

            for r in rows

        ]

    # -----------------------------------

    def search(self, keyword):

        keyword = f"%{keyword}%"

        rows = self.db.fetchall(

            """

            SELECT *

            FROM categories

            WHERE

            name LIKE ?

            OR

            description LIKE ?

            ORDER BY name

            """,

            (

                keyword,

                keyword

            )

        )

        return [

            Category.from_row(r)

            for r in rows

        ]

    # -----------------------------------

    def total(self):

        row = self.db.fetchone(

            """

            SELECT COUNT(*) total

            FROM categories

            """

        )

        return row["total"]

    # -----------------------------------

    def close(self):

        self.db.close()