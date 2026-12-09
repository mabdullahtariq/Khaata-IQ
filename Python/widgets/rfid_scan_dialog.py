import customtkinter as ctk

from utils.helpers import center_on_parent
from utils.theme import Theme


class RFIDScanDialog(ctk.CTkToplevel):
    """
    Small modal that listens for a single RFID scan and reports the
    UID back via callback. Used by ProductDialog's "Scan" button
    (Task 6: RFID UID should be scanned, not hand-typed).
    """

    def __init__(self, master, service, callback):

        super().__init__(master)

        self.service = service
        self.callback = callback

        # Guards against the listener being stopped/the callback being
        # fired twice - e.g. a scan arriving in the same instant the
        # user clicks Cancel.
        self._finished = False

        center_on_parent(self, master, 420, 320)
        self.title("Scan RFID Card")
        self.resizable(False, False)
        self.grab_set()

        # If the user closes the window directly (the OS's X button)
        # instead of clicking Cancel, still stop the listener - the
        # read loop would otherwise keep running with a callback
        # pointed at this now-destroyed dialog.
        self.protocol("WM_DELETE_WINDOW", self.cancel)

        self.status = ctk.CTkLabel(
            self,
            text="Waiting for RFID Card...",
            font=Theme.SUBHEADING
        )
        self.status.pack(pady=(50, 10))

        self.uid_label = ctk.CTkLabel(
            self,
            text="",
            font=("Consolas", 18)
        )
        self.uid_label.pack()

        ctk.CTkButton(
            self,
            text="Cancel",
            width=140,
            fg_color="gray30",
            command=self.cancel
        ).pack(pady=30)

        self.service.start(self.card_detected)

    def card_detected(self, uid):
        # Invoked from the RFID background thread - marshal back onto
        # the main thread before touching any widget.
        self.after(0, lambda: self.finish(uid))

    def finish(self, uid):

        if self._finished:
            return

        self._finished = True

        self.uid_label.configure(text=uid)
        self.service.stop()
        self.callback(uid)
        self.destroy()

    def cancel(self):

        if not self._finished:
            self._finished = True
            self.service.stop()

        self.destroy()
