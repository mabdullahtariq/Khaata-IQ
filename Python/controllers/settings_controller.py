from database import Database


class SettingsController:
    """
    Thin key/value wrapper around the `settings` table (already part
    of the schema, but nothing in the app used it until now).
    """

    def __init__(self):

        self.db = Database()

    def get(self, key, default=None):

        row = self.db.fetchone(

            "SELECT value FROM settings WHERE key=?",

            (key,)

        )

        if row is None:
            return default

        return row["value"]

    def set(self, key, value):

        self.db.execute(

            """
            INSERT INTO settings(key, value)
            VALUES(?, ?)
            ON CONFLICT(key) DO UPDATE SET value=excluded.value
            """,

            (key, value)

        )

    def close(self):

        self.db.close()
