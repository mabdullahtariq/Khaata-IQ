from dataclasses import dataclass
from typing import Optional
from datetime import datetime


@dataclass
class Sale:

    id: Optional[int] = None

    invoice_no: str = ""

    product_id: int = 0

    quantity: int = 0

    unit_price: float = 0

    total_price: float = 0

    payment_method: str = "Cash"

    cashier: str = ""

    created_at: Optional[datetime] = None

    @classmethod
    def from_row(cls, row):

        if row is None:
            return None

        return cls(

            id=row["id"],

            invoice_no=row["invoice_no"],

            product_id=row["product_id"],

            quantity=row["quantity"],

            unit_price=row["unit_price"],

            total_price=row["total_price"],

            payment_method=row["payment_method"],

            cashier=row["cashier"],

            created_at=row["created_at"]

        )