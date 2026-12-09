from controllers.inventory_controller import InventoryController
from controllers.product_controller import ProductController
from services.rfid_service import RFIDService


class RFIDController:

    def __init__(self):

        self.service = RFIDService()

        self.inventory = InventoryController()

        self.products = ProductController()

    # --------------------------------------------------
    def start(self, callback):
        self.service.start(callback)


    def ports(self):

        return self.service.available_ports()


    def read_uid(self):

        return self.service.read_uid()

    # --------------------------------------------------

    def connect(self, port):

        if (
            self.service.serial_port
            and
            self.service.serial_port.is_open
        ):
            return

        self.service.connect(port)

    # --------------------------------------------------

    def disconnect(self):

        self.service.disconnect()

    # --------------------------------------------------

    def scan(self, callback):

        self.service.start(callback)

    # --------------------------------------------------

    def stop(self):

        self.service.stop()

    # --------------------------------------------------

    def get_product(self, uid):

        return self.inventory.product_by_rfid(uid)

    # --------------------------------------------------

    def stock_in(
        self,
        uid,
        quantity,
        remarks="RFID Scan"
    ):

        if quantity <= 0:
         raise ValueError("Quantity must be greater than zero.")

        product = self.get_product(uid)

        if product is None:
         raise ValueError(
            f"RFID '{uid}' is not assigned to any product."
        )

        self.inventory.stock_in(
            product.id,
            quantity,
            remarks
        )

        self.inventory.db.execute(
            """
            INSERT INTO rfid_logs(
            uid,
            action
           )
           VALUES(?,?)
           """,
           (
            uid,
            "STOCK_IN"
           )
        )

        return product

    # --------------------------------------------------

    def stock_out(
        self,
        uid,
        quantity,
        remarks="RFID Scan"
   ):

        if quantity <= 0:
         raise ValueError("Quantity must be greater than zero.")

        product = self.get_product(uid)

        if product is None:
         raise ValueError(
            f"RFID '{uid}' is not assigned to any product."
        )

        self.inventory.stock_out(
         product.id,
         quantity,
         remarks
       )

        self.inventory.db.execute(
            """
            INSERT INTO rfid_logs(
                uid,
                action
            )
            VALUES(?,?)
            """,
            (
             uid,
             "STOCK_OUT"
            )
        )

        return product

    # --------------------------------------------------

    def close(self):

        self.inventory.close()

        self.products.close()