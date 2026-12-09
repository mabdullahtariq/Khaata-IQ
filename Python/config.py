from pathlib import Path

# ==========================================================
# PATHS
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent

PROJECT_ROOT = BASE_DIR.parent

DATABASE_DIR = BASE_DIR / "database"

# Exports live at the project root (not inside Python/) so they sit
# alongside the project's other top-level folders (Arduino_Ide,
# Database, Images) as a clearly visible, user-facing output folder -
# not buried inside the application's own source directory.
EXPORT_DIR = PROJECT_ROOT / "Exports"

REPORTS_EXPORT_DIR = EXPORT_DIR / "Reports"
RECEIPTS_EXPORT_DIR = EXPORT_DIR / "Receipts"
POWERBI_EXPORT_DIR = EXPORT_DIR / "PowerBI"

ASSETS_DIR = BASE_DIR / "assets"
IMAGE_DIR = ASSETS_DIR / "images"
ICON_DIR = ASSETS_DIR / "icons"

for folder in [
    DATABASE_DIR,
    EXPORT_DIR,
    REPORTS_EXPORT_DIR,
    RECEIPTS_EXPORT_DIR,
    POWERBI_EXPORT_DIR,
    ASSETS_DIR,
    IMAGE_DIR,
    ICON_DIR,
]:
    folder.mkdir(parents=True, exist_ok=True)

# ==========================================================
# DATABASE
# ==========================================================

DATABASE_NAME = "retailiq.db"

DATABASE_PATH = DATABASE_DIR / DATABASE_NAME

# ==========================================================
# APP
# ==========================================================

APP_NAME = "Khaata IQ"

VERSION = "2.0"

WINDOW_WIDTH = 1920
WINDOW_HEIGHT = 1080

MIN_WIDTH = 1200
MIN_HEIGHT = 700

# ==========================================================
# THEME
# ==========================================================

THEME = "dark"

PRIMARY = "#3B82F6"
PRIMARY_HOVER = "#2563EB"
PRIMARY_SOFT = "#1E3A6E"

SUCCESS = "#22C55E"
SUCCESS_SOFT = "#14532D"

WARNING = "#F59E0B"
WARNING_SOFT = "#78350F"

DANGER = "#EF4444"
DANGER_HOVER = "#DC2626"
DANGER_SOFT = "#7F1D1D"

BACKGROUND = "#111827"
SURFACE = "#0B1220"
CARD = "#1F2937"
CARD_HOVER = "#243044"

TEXT = "#F9FAFB"
SUBTEXT = "#9CA3AF"
MUTED = "#6B7280"

BORDER = "#374151"
HAIRLINE = "#1F2A3B"

FONT = "Segoe UI"

# Chart accent series (used by the dashboard's Monthly Sales chart)
CHART_LINE = PRIMARY
CHART_FILL = "#1E3A6E"
CHART_GRID = "#1F2937"

# ==========================================================
# LOGIN
# ==========================================================

DEFAULT_ADMIN_USERNAME = "admin"

DEFAULT_ADMIN_PASSWORD = "admin123"

# ==========================================================
# RFID
# ==========================================================

SERIAL_PORT = "COM3"

BAUD_RATE = 9600

SERIAL_TIMEOUT = 1

# ==========================================================
# EXPORTS
# ==========================================================

EXCEL_EXPORT_NAME = "KhaataIQ_Report.xlsx"

PDF_EXPORT_NAME = "KhaataIQ_Report.pdf"