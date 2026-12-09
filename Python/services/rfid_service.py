import re
import serial
import serial.tools.list_ports
import threading
import time

# The Arduino firmware sends scan lines as "RFID Read: <uid>", e.g.
# "RFID Read: 91 A0 C6 01", plus a one-time boot line on startup,
# "Khaata IQ RFID Ready" (not a UID - must never be mistaken for one).
_SCAN_LINE_PATTERN = re.compile(
    r"^RFID Read:\s*([0-9A-Fa-f]{2}(?:\s[0-9A-Fa-f]{2})*)\s*$",
    re.IGNORECASE
)

# Some earlier firmware revisions sent just the bare UID with no
# prefix at all. Accepting that too means this isn't silently broken
# if the physical board hasn't been re-flashed with the latest sketch
# yet - and it's exactly this kind of mismatch (firmware says one
# thing, Python's parser expects another) that can make a scan show
# up correctly in the Arduino Serial Monitor while never reaching the
# Python callback.
_BARE_UID_PATTERN = re.compile(r"^[0-9A-Fa-f]{2}(?:\s[0-9A-Fa-f]{2})*$")


def _extract_uid(line):
    """
    Pulls a normalized UID (uppercase, single-space-separated hex
    byte pairs) out of one line of serial input, or returns None if
    the line isn't a scan at all (boot message, noise, partial read).
    """

    line = line.strip()

    if not line:
        return None

    match = _SCAN_LINE_PATTERN.match(line)

    if match:
        return match.group(1).strip().upper()

    if _BARE_UID_PATTERN.match(line):
        return line.upper()

    return None


class RFIDService:
    """
    Shared RFID reader service.

    This is implemented as a singleton (one instance per process) because
    every view (RFIDView, POSView, ...) creates its own RFIDController,
    and each RFIDController used to build its own RFIDService. That meant
    the serial connection made on the RFID page was invisible to the POS
    page. Sharing a single instance lets "Connect" on one page and "Scan"
    on another page work against the same physical reader/connection.
    """

    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True

        self.serial_port = None
        self.running = False
        self.callback = None
        self.thread = None
        self.last_uid = ""
        self.last_scan_time = 0.0

        # Minimum time before the same card can trigger another
        # callback. Prevents an accidental double Stock In/Out (or a
        # duplicate POS scan) if a card is tapped, lifted and tapped
        # again in quick succession.
        self.SCAN_COOLDOWN_SECONDS = 2.0

    # ----------------------------------------

    def available_ports(self):
        return [
            port.device
            for port in serial.tools.list_ports.comports()
        ]

    # ----------------------------------------

    def connect(self, port, baudrate=9600):

        if self.serial_port and self.serial_port.is_open:
            return

        self.serial_port = serial.Serial(
            port,
            baudrate,
            timeout=0.1
        )

        time.sleep(2)

    # ----------------------------------------

    def start(self, callback):

        # Always point at the most recent caller's callback, even if
        # the read loop is already running - otherwise switching pages
        # (RFID -> POS) would leave the reader still calling back into
        # a view that's no longer on screen.
        self.callback = callback

        if self.running:
            return

        self.running = True

        self.thread = threading.Thread(
            target=self.read_loop,
            daemon=True
        )

        self.thread.start()

    # ----------------------------------------

    def read_loop(self):

        while self.running:

            uid = self.read_uid()

            if uid:

                now = time.time()

                is_duplicate = (
                    uid == self.last_uid
                    and (now - self.last_scan_time) < self.SCAN_COOLDOWN_SECONDS
                )

                if not is_duplicate:

                    print("RFID Read:", uid)

                    self.last_uid = uid
                    self.last_scan_time = now

                    if self.callback:
                        self.callback(uid)

            time.sleep(0.15)

    # ----------------------------------------

    def stop(self):
        self.running = False

    # ----------------------------------------

    def read_uid(self):

        if (
            self.serial_port
            and
            self.serial_port.in_waiting
        ):

            line = (
                self.serial_port.readline()
                .decode(errors="ignore")
                .strip()
            )

            return _extract_uid(line)

        return None

    # ----------------------------------------

    def disconnect(self):

        self.running = False

        if self.serial_port:

            if self.serial_port.is_open:
                self.serial_port.close()