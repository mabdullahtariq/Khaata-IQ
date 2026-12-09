import threading

import customtkinter as ctk
from tkinter import messagebox

from controllers.rfid_controller import RFIDController
from widgets.toast import show_toast
from utils.theme import Theme


class RFIDView(ctk.CTkFrame):

    def __init__(self, master):

        super().__init__(master)

        self.controller = RFIDController()

        self.pack(fill="both", expand=True)

        self.build_ui()

        self.listening = False
        self.current_uid = None

    # --------------------------------------------------

    def build_ui(self):

        ctk.CTkLabel(

            self,

            text="RFID Scanner",

            font=Theme.PAGE_TITLE

        ).pack(

            pady=25

        )

        ports = self.controller.ports()

        self.port = ctk.CTkComboBox(

            self,

            values=ports if ports else ["No COM Port"]

        )

        self.port.pack(

            pady=15

        )

        self.connect_btn = ctk.CTkButton(

            self,

            text="Connect",

            command=self.connect

        )

        self.connect_btn.pack(

            pady=5

        )

        self.disconnect_btn = ctk.CTkButton(

            self,

            text="Disconnect",

            fg_color="gray30",

            command=self.disconnect

        )

        self.disconnect_btn.pack(

            pady=5

        )

        self.status = ctk.CTkLabel(

            self,

            text="Disconnected"

        )

        self.status.pack(

            pady=15

        )

        buttons = ctk.CTkFrame(self)
        buttons.pack(pady=15)

        ctk.CTkButton(
            buttons,
            text="Start Listening",
            command=self.start_listening,
            width=160
        ).grid(row=0, column=0, padx=5)

        ctk.CTkButton(
            buttons,
            text="Stop",
            command=self.stop_listening,
            width=160
        ).grid(row=0, column=1, padx=5)

        ctk.CTkButton(
            buttons,
            text="Quick Stock In (+1)",
            command=lambda: self.quick_stock_in_current(),
            width=160
        ).grid(row=0, column=2, padx=5)

        ctk.CTkButton(
            buttons,
            text="Quick Stock Out (-1)",
            command=lambda: self.quick_stock_out_current(),
            width=160
        ).grid(row=0, column=3, padx=5)

        self.result = ctk.CTkTextbox(

            self,

            width=600,

            height=250

        )

        self.result.pack(

            pady=20
        )
        # --------------------------------------------------
    # CONNECT
    # --------------------------------------------------

    def connect(self):

        port = self.port.get()

        if not port or port == "No COM Port":

            messagebox.showwarning(
                "No Port Selected",
                "Please select a COM port first."
            )
            return

        self.connect_btn.configure(state="disabled", text="Connecting...")
        self.status.configure(text="⏳ Connecting...")

        def worker():

            try:
                self.controller.connect(port)
                self.after(0, lambda: self._connect_succeeded(port))

            except Exception as e:
                error_message = str(e)
                self.after(0, lambda msg=error_message: self._connect_failed(msg))

        threading.Thread(target=worker, daemon=True).start()

    def _connect_succeeded(self, port):

        self.connect_btn.configure(state="normal", text="Connect")

        self.status.configure(
            text=f"🟢 Connected : {port}"
        )

        show_toast(self, f"RFID reader connected ({port}).", kind="success")

    def _connect_failed(self, error):

        self.connect_btn.configure(state="normal", text="Connect")

        self.status.configure(text="🔴 Not Connected")

        messagebox.showerror(
            "Connection Error",
            str(error)
        )

    def disconnect(self):

        self.stop_listening()

        self.controller.disconnect()

        self.status.configure(text="Disconnected")


    # --------------------------------------------------
    # CARD DETECTED
    # --------------------------------------------------

    def card_detected(self, uid):
        # This is invoked from RFIDService's background reader thread.
        # Never touch Tkinter widgets from a non-main thread - hop back
        # onto the main thread via `after()` before doing any UI work.
        self.after(0, lambda: self._handle_card_detected(uid))

    def _handle_card_detected(self, uid):

        self.current_uid = uid

        self.status.configure(
            text="✅ Card Detected"
        )        

        product = self.controller.get_product(uid)



        self.result.delete(

            "1.0",

            "end"

        )

        if product is None:

            self.result.insert(

                "end",

                "Unknown RFID Card\n\n"

            )

            self.result.insert(

                "end",

                f"UID : {uid}"

            )

            return

        self.result.insert(

            "end",

            f"RFID UID : {uid}\n\n"

        )

        self.result.insert(

            "end",

            f"Product : {product.name}\n"

        )

        self.result.insert(

            "end",

            f"SKU : {product.sku}\n"

        )

        self.result.insert(

            "end",

            f"Brand : {product.brand}\n"

        )

        self.result.insert(

            "end",

            f"Quantity : {product.quantity}\n"

        )

        self.result.insert(

            "end",

            f"Location : {product.location}\n"

        )

        self.result.insert(

            "end",

            f"Purchase : Rs {product.purchase_price}\n"

        )

        self.result.insert(

            "end",

            f"Selling : Rs {product.selling_price}\n"

        )

        self.after(
            2000,
            lambda: self.status.configure(
                text="🟢 Waiting for RFID Card..."
            )
        )

    # --------------------------------------------------
    # QUICK STOCK IN / OUT (bound to the toolbar buttons)
    # --------------------------------------------------

    def quick_stock_in_current(self):

        if not self.current_uid:

            messagebox.showwarning(
                "No Card Scanned",
                "Scan an RFID card first."
            )

            return

        self.quick_stock_in(self.current_uid)

    def quick_stock_out_current(self):

        if not self.current_uid:

            messagebox.showwarning(
                "No Card Scanned",
                "Scan an RFID card first."
            )

            return

        self.quick_stock_out(self.current_uid)

    # --------------------------------------------------
    # QUICK STOCK IN
    # --------------------------------------------------

    def quick_stock_in(self, uid, qty=1):

        try:

            product = self.controller.stock_in(

                uid,

                qty,

                "RFID Quick Stock In"

            )

            messagebox.showinfo(

                "Success",

                f"{product.name} +{qty}"

            )

            self.card_detected(uid)

        except Exception as e:

            messagebox.showerror(

                "Error",

                str(e)

            )

    # --------------------------------------------------
    # QUICK STOCK OUT
    # --------------------------------------------------

    def quick_stock_out(self, uid, qty=1):

        try:

            product = self.controller.stock_out(

                uid,

                qty,

                "RFID Quick Stock Out"

            )

            messagebox.showinfo(

                "Success",

                f"{product.name} -{qty}"

            )

            self.card_detected(uid)

        except Exception as e:

            messagebox.showerror(

                "Error",

                str(e)

            )

    # --------------------------------------------------
    # REFRESH PORTS
    # --------------------------------------------------

    def refresh_ports(self):

        ports = self.controller.ports()

        if ports:

            self.port.configure(

                values=ports

            )

            self.port.set(

                ports[0]

            )



    def start_listening(self):

        if self.listening:
            return

        if self.controller.service.serial_port is None:

            messagebox.showwarning(
                "Not Connected",
                "Please connect the RFID reader first."
            )

            return

        self.listening = True

        self.status.configure(
            text="🟢 Waiting for RFID Card..."
        )

        self.controller.start(self.card_detected)


    def stop_listening(self):

        self.listening = False

        self.controller.stop()

        self.status.configure(
            text="Stopped"
        )
           

    # --------------------------------------------------
    # DESTROY
    # --------------------------------------------------

    def destroy(self):

        if self.listening:
            self.controller.stop()

        self.controller.close()

        super().destroy()    