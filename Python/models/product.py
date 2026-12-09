from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Product:
    """
    Product Model
    Used throughout the application.
    """

    id: Optional[int] = None

    # RFID
    rfid_uid: str = ""

    # Basic
    sku: str = ""
    barcode: str = ""

    name: str = ""
    brand: str = ""
    description: str = ""

    # Relations
    category_id: Optional[int] = None
    supplier_id: Optional[int] = None

    category_name: str = ""
    supplier_name: str = ""

    # Pricing
    purchase_price: float = 0.0
    selling_price: float = 0.0

    # Inventory
    quantity: int = 0
    minimum_stock: int = 5

    # Extra
    unit: str = "pcs"
    location: str = ""
    image_path: str = ""

    # Status
    active: bool = True

    # Dates
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    @property
    def stock_value(self):

        return round(
            self.purchase_price * self.quantity,
            2
        )

    @property
    def profit_per_unit(self):

        return round(
            self.selling_price - self.purchase_price,
            2
        )

    @property
    def total_profit(self):

        return round(
            self.profit_per_unit * self.quantity,
            2
        )

    @property
    def is_low_stock(self):

        return self.quantity <= self.minimum_stock

    def to_dict(self):

        return {

            "id": self.id,

            "rfid_uid": self.rfid_uid,

            "sku": self.sku,

            "barcode": self.barcode,

            "name": self.name,

            "brand": self.brand,

            "description": self.description,

            "category_id": self.category_id,

            "supplier_id": self.supplier_id,

            "purchase_price": self.purchase_price,

            "selling_price": self.selling_price,

            "quantity": self.quantity,

            "minimum_stock": self.minimum_stock,

            "unit": self.unit,

            "location": self.location,

            "image_path": self.image_path,

            "active": self.active,

            "created_at": self.created_at,

            "updated_at": self.updated_at

        }

    @classmethod
    def from_row(cls, row):

        if row is None:
            return None

        return cls(

            id=row["id"],

            rfid_uid=row["rfid_uid"],

            sku=row["sku"],

            barcode=row["barcode"],

            name=row["name"],

            brand=row["brand"],

            description=row["description"],

            category_id=row["category_id"],

            supplier_id=row["supplier_id"],

            category_name=row["category_name"] if "category_name" in row.keys() else "",

            supplier_name=row["supplier_name"] if "supplier_name" in row.keys() else "",

            purchase_price=row["purchase_price"],

            selling_price=row["selling_price"],

            quantity=row["quantity"],

            minimum_stock=row["minimum_stock"],

            unit=row["unit"],

            location=row["location"],

            image_path=row["image_path"],

            active=bool(row["active"]),

            created_at=row["created_at"],

            updated_at=row["updated_at"]

        )