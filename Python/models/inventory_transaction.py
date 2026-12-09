from dataclasses import dataclass
from typing import Optional
from datetime import datetime


@dataclass
class InventoryTransaction:

    id: Optional[int] = None

    product_id: int = 0

    transaction_type: str = ""

    quantity: int = 0

    previous_quantity: int = 0

    new_quantity: int = 0

    remarks: str = ""

    created_by: str = ""

    created_at: Optional[datetime] = None

    @classmethod
    def from_row(cls, row):

        if row is None:
            return None

        return cls(

            id=row["id"],

            product_id=row["product_id"],

            transaction_type=row["transaction_type"],

            quantity=row["quantity"],

            previous_quantity=row["previous_quantity"],

            new_quantity=row["new_quantity"],

            remarks=row["remarks"],

            created_by=row["created_by"],

            created_at=row["created_at"]

        )