import bcrypt
from database import Database


class AuthController:

    def __init__(self):

        self.db = Database()

    def login(self, username, password):

        user = self.db.fetchone(

            """

            SELECT *

            FROM users

            WHERE username=?

            """,

            (username,)

        )

        if user is None:

            return False, "Invalid username."

        if bcrypt.checkpw(

            password.encode(),

            user["password"].encode()

        ):

            session_user = dict(user)

            # The bcrypt hash is only needed for the check above -
            # keep it out of the in-memory session object.
            session_user.pop("password", None)

            return True, session_user

        return False, "Incorrect password."

    def close(self):

        self.db.close()