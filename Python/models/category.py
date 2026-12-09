from dataclasses import dataclass
from typing import Optional


@dataclass
class Category:

    id: Optional[int] = None

    name: str = ""

    description: str = ""

    active: bool = True

    @classmethod
    def from_row(cls, row):

        if row is None:
            return None

        return cls(

            id=row["id"],

            name=row["name"],

            description=row["description"],

            active=bool(row["active"])

        )