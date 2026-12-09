from dataclasses import dataclass
from typing import Optional


@dataclass
class Supplier:

    id: Optional[int] = None

    company: str = ""

    contact_person: str = ""

    phone: str = ""

    email: str = ""

    address: str = ""

    active: bool = True

    @classmethod
    def from_row(cls, row):

        if row is None:
            return None

        return cls(

            id=row["id"],

            company=row["company"],

            contact_person=row["contact_person"],

            phone=row["phone"],

            email=row["email"],

            address=row["address"],

            active=bool(row["active"])

        )