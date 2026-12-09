# Khaata IQ

> **Smart Retail. Smarter Decisions.**

**Professional RFID-Enabled Inventory & Point-of-Sale System**

Khaata IQ is a desktop inventory management and point-of-sale (POS) application built for small-to-medium retail stores. It combines a modern, dark-themed CustomTkinter desktop interface with a real RFID hardware integration (Arduino Uno + RC522), giving staff a fast, tactile way to receive stock, sell products, and track inventory in real time — no barcode scanner required.

The application is built on a clean Model–View–Controller (MVC) architecture with a local SQLite database, so it runs fully offline with no server or internet connection required.

---

## Table of Contents

- [Overview](#khaata-iq)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Hardware Used](#hardware-used)
- [Folder Structure](#folder-structure)
- [Installation](#installation)
- [Launching the App](#launching-the-app)
- [Default Credentials](#default-credentials)
- [Database](#database)
- [Screenshots](#screenshots)
- [Known Limitations](#known-limitations)
- [Future Improvements](#future-improvements)
- [License](#license)
- [Credits](#credits)

---

## Features

### 🔐 Login
- Administrator login screen on every start-up (bcrypt-hashed passwords), with a **Logout** button in the top bar that returns to the login screen

### 📊 Dashboard
- Live "Revenue Today" and "Today's Orders" metrics
- Product count, total inventory value, and low-stock count at a glance
- Monthly sales trend chart
- Recent inventory activity feed (stock in / stock out)
- Best-selling products leaderboard

### 📦 Product Management
- Full CRUD (create, read, update, delete) for products
- SKU, barcode, and RFID UID tracking per product
- Category and supplier assignment
- Purchase price, selling price, quantity, and minimum stock threshold
- Live search by name, SKU, brand, category, or supplier
- A product that already has sales or stock history cannot be deleted (this protects past reports)
- Duplicate SKU / duplicate RFID protection with friendly error messages

### 🏷️ Categories & Suppliers
- Simple CRUD management for product categories and suppliers
- Used throughout Products, Reports, and Analytics for filtering and grouping

### 📥 Inventory Control
- Manual Stock In / Stock Out with a searchable product picker
- Full transaction history (who, what, when, and remarks)
- Low-stock report with one-click access from the toolbar
- Every stock adjustment is written atomically (quantity change + audit log entry together)

### 📡 RFID Integration
- Connect to an Arduino-based RFID reader over a serial (COM) port
- Live "Waiting for Card" / "Card Detected" / "Unknown Card" states
- Quick Stock In (+1) / Quick Stock Out (−1) directly from a scanned card
- The same card can be scanned again after being removed and re-presented — it isn't permanently blocked after its first scan
- Duplicate-scan cooldown on both the firmware (time-windowed, guards against read flicker) and the Python side (prevents accidental double stock movements from a single tap)
- Shared connection across pages — connect once on the RFID page, and the POS page's "RFID Scan" immediately works too

### 🛒 Point of Sale (POS)
- Fast product search and cart building
- RFID-based "scan to add to cart" workflow
- Automatic stock deduction and inventory transaction logging on checkout
- Invoice number generation per sale
- PDF receipt generated after every checkout

### 📈 Analytics
- Top-selling products
- Monthly sales trend
- Auto-refreshing dashboard stats

### 🧾 Reports & Exports
- Sales Report with date-range filtering and summary totals
- Inventory Report and Low Stock Report
- **Export to Excel (.xlsx)** — formatted, styled workbook
- **Export to PDF** — formatted, print-ready table report
- **Export to CSV**
- **Power BI data export** — CSV files in `Exports/PowerBI/` are refreshed automatically whenever data changes

### ⚙️ Settings
- Company information (used on receipts and exported reports)
- Default low-stock threshold, configurable export folder
- Database **Backup Now** / **Restore From Backup**
- **Add to Desktop** — creates a Windows desktop shortcut, pointing at either `python main.py` or a packaged `.exe`, whichever applies
- Light / Dark / System appearance mode, saved and restored across restarts

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.11+ (Python 3.14 was used during development) |
| GUI Framework | [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) (built on Tkinter) |
| Database | SQLite 3 (via the built-in `sqlite3` module, WAL mode) |
| Charts | Matplotlib (embedded via `FigureCanvasTkAgg`) |
| Images / Icons | Pillow (PIL) — procedurally generated icon set, no external icon assets |
| Authentication | bcrypt (password hashing) |
| Serial / RFID Communication | pyserial |
| Excel Export | openpyxl |
| PDF Export | ReportLab |
| Data Handling | pandas (listed in `requirements.txt`; not currently imported by the code) |
| Firmware | Arduino (C++), MFRC522 and LiquidCrystal libraries |
| Architecture | MVC (Models / Views / Controllers), with a Services layer for hardware, exports, and analytics |

---

## Hardware Used

Khaata IQ's RFID features are powered by a small, low-cost hardware setup connected to the PC over USB serial (9600 baud):

| Component | Purpose |
|---|---|
| **Arduino Uno** | Microcontroller running the RFID firmware (`Arduino_Ide/Arduino_Ide.ino`), communicates with the desktop app over serial |
| **RC522 RFID Reader/Writer (MFRC522, SPI)** | Reads the UID of RFID tags/cards tapped by staff |
| **16x2 Character LCD** | Shows reader status ("Khaata IQ RFID / Scan Card") and the last scanned UID directly on the device |
| **Red & Green LEDs** | Red blinks while waiting for a card; green lights when a card has been read |
| **Buzzer** | One short beep each time a card is read |

**Wiring (as configured in the firmware):**

| Pin | Component |
|---|---|
| D9 / D10 | RC522 RST / SDA(SS) |
| D2–D7 | 16x2 LCD (4-bit mode) |
| A0 | Red LED |
| A1 | Green LED |
| A2 | Buzzer |

> The firmware reads and reports card UIDs. It does not know which products exist, and the current serial protocol is one-way: the application does not send commands back to the Arduino. Therefore, the LCD, LEDs, and buzzer confirm that a card was physically read; whether the UID matches a product is shown in the desktop application.

**Scan behavior:** the Arduino reads a card's UID once per physical presentation — the same card can be scanned again after being lifted and re-presented, it is not permanently blocked after its first scan. A short time-windowed debounce (not a permanent block) guards against a stationary card triggering multiple rapid reads. On every scan, the UID is sent to Khaata IQ over serial, the LCD shows "Card Detected" with the UID, and the green LED + a short beep confirm the read. Khaata IQ then looks up the UID in its product database and displays the match (or an unknown-card status) in the desktop application. The reader display automatically returns to "Khaata IQ RFID / Scan Card" after a couple of seconds.

> The application also runs perfectly fine without the hardware attached — RFID features simply stay idle until a reader is connected, and all other features (Products, POS, Reports, Analytics, etc.) work independently.

---

## Folder Structure

```
Khaata-IQ/
├── Arduino_Ide/
│   ├── Arduino_Ide.ino              # RC522 + LCD + LED/buzzer firmware
│   └── RFID_Diagnostic/             # standalone hardware test sketch (no PC app needed)
├── Images/                          # Khaata IQ application screenshots
├── requirements.txt
├── README.md
└── Python/                          # the application itself
    ├── main.py                      # entry point - run this to launch the app
    ├── app.py                       # root window, splash -> login -> dashboard flow
    ├── config.py                    # paths, color palette, app constants
    ├── database.py                  # SQLite connection, schema, transactions
    ├── database/retailiq.db         # demo database used by the app
    ├── backups/                     # created by Settings -> Backup Now
    ├── retailiq.log                 # runtime error log (created automatically)
    ├── test_widgets.py              # small manual widget smoke script (not part of the app)
    │
    ├── controllers/                 # business logic - one per domain
    ├── models/                      # typed row wrappers (Product, Category, Supplier, Sale, ...)
    ├── services/                    # rfid, excel, pdf, csv, receipts, Power BI export, backup, shortcut
    ├── views/                       # one screen per file (login, splash, dashboard, products, ...)
    ├── widgets/                     # reusable UI components (sidebar, navbar, dialogs, charts, ...)
    ├── utils/                       # theme, icons, validators, helpers, events
    └── assets/                      # images/ and icons/ (optional, currently empty)
```



---

## Installation

### Prerequisites
- **Windows** with Python 3.11 or newer installed (Python 3.14 was used during development)
- (Optional, for RFID features) An Arduino Uno flashed with `Arduino_Ide/Arduino_Ide.ino`, wired to an RC522 reader, 16x2 LCD, LEDs, and buzzer as described above, connected via USB

### 1. Clone or download the project

```bash
Download the repository using **Code → Download ZIP** on GitHub, extract it, and open a terminal in the extracted `Khaata-IQ` project folder.
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

> If you received this project with a `.venv` folder already inside it, it only works on the machine it was created on (its settings point at that PC's Python install). On any other PC, delete it and create a fresh one as shown above.

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

> On Linux, you may also need your distro's Tk package if it isn't already installed, e.g. `sudo apt install python3-tk`.

### 4. (Optional) Flash the Arduino firmware

Open `Arduino_Ide/Arduino_Ide.ino` in the Arduino IDE, install the **MFRC522** and **LiquidCrystal** libraries via the Library Manager, select your board/port, and upload.

### 5. Run the application

See [Launching the App](#launching-the-app) below.

### 6. Connect your RFID reader (optional)

Open the **RFID** page inside the app, select the correct COM port, and click **Connect**. Once connected, the reader stays connected as you navigate between pages (including POS), until you click **Disconnect**.

### 7. (Optional) Add a Desktop shortcut

On Windows, go to **Settings → Desktop Shortcut → Add to Desktop** to create a "Khaata IQ" shortcut without leaving the app. It launches `main.py` with your current Python interpreter when running from source, or the packaged `.exe` directly once Khaata IQ is built as one.

---

## Launching the App

On Windows (PowerShell or Command Prompt), from the project folder:

```bat
cd Python
..\.venv\Scripts\python.exe main.py
```

or, with the virtual environment activated:

```bat
cd Python
python main.py
```

Start-up order: splash screen -> **login screen** -> dashboard. The window opens maximized (title bar and taskbar stay visible). Use the **Logout** button in the top bar to return to the login screen.

---

## Default Credentials

The included demo database has one administrator account:

| Field | Value |
|---|---|
| Username | `admin` (lower-case; usernames are case-sensitive) |
| Password | `admin123` |

> ⚠️ These are demonstration credentials. There is no in-app "change password" screen yet. To set a new password, run this once from the `Python` folder (replace `NEW_PASSWORD`), then log in with it:
>
> ```bat
> ..\.venv\Scripts\python.exe -c "import bcrypt,sqlite3; c=sqlite3.connect('database/retailiq.db'); c.execute('UPDATE users SET password=? WHERE username=?', (bcrypt.hashpw(b'NEW_PASSWORD', bcrypt.gensalt()).decode(), 'admin')); c.commit()"
> ```
>
> If the `users` table is ever empty, the app recreates `admin` / `admin123` on the next start.

---

## Screenshots

The screenshots below show the Khaata IQ interface.

| Dashboard | Products |
|---|---|
| ![Dashboard](Images/dashboard.png) | ![Products](Images/products.png) |

| Inventory | RFID Scanner |
|---|---|
| ![Inventory](Images/inventory.png) | ![RFID Scanner](Images/rfid.png) |

| Reports | Analytics |
|---|---|
| ![Reports](Images/reports.png) | ![Analytics](Images/analytics.png) |

---

## Database

**Which file is used:** `Python/database/retailiq.db`. The path is built from the location of `config.py` (not from the working directory), so it stays correct wherever the project folder is moved to. The repository includes one demo database at this path; the app uses it directly.

**Other generated files:** backups go to `Python/backups/retailiq_backup_<timestamp>.db`; while the app runs you may also see `retailiq.db-wal` / `-shm` next to the database (normal for SQLite WAL mode - do not delete them while the app is open).

**Backup / restore:** Settings -> *Backup Now* writes a consistent snapshot. *Restore From Backup* replaces **all** current data with the chosen file (non-Khaata IQ files are rejected) and the app must be restarted afterwards.

**Timestamps** are stored as local date-time text (no time-zone suffix), which is also how the demo data was created.

### Schema

Khaata IQ uses a single local SQLite database (`retailiq.db`, WAL mode) with the following tables:

| Table | Purpose | Key Columns |
|---|---|---|
| **users** | Login accounts | `username` (unique), `password` (bcrypt hash), `role` |
| **categories** | Product categories | `name` (unique), `description` |
| **suppliers** | Supplier directory | `company`, `contact_person`, `phone`, `email`, `address` |
| **products** | Product catalog | `rfid_uid` (unique), `sku` (unique), `barcode`, `name`, `category_id` → categories, `supplier_id` → suppliers, `purchase_price`, `selling_price`, `quantity`, `minimum_stock`, `location` |
| **sales** | POS sale line items | `invoice_no`, `product_id` → products, `quantity`, `unit_price`, `total_price`, `payment_method`, `cashier`, `created_at` |
| **inventory_transactions** | Full audit trail of every stock movement | `product_id` → products, `transaction_type` (`IN`/`OUT`), `quantity`, `previous_quantity`, `new_quantity`, `remarks`, `created_by` |
| **rfid_logs** | Raw log of RFID-triggered stock actions | `uid`, `action`, `created_at` |
| **settings** | App preferences (key/value) | `key` (unique), `value` |

**Indexes** are maintained on `products.rfid_uid`, `products.sku`, `sales.invoice_no`, and `inventory_transactions.product_id` for fast lookups.

**Referential integrity:** `products.category_id` / `products.supplier_id` reference `categories`/`suppliers`; `sales.product_id` and `inventory_transactions.product_id` reference `products`. SQLite foreign-key enforcement is not switched on, so the application protects this itself (for example, products with sales or stock history cannot be deleted).

---

## Known Limitations

- **No role-based permissions.** The `role` column exists, but nothing in the app checks it; there is one administrator account and no in-app user or password management.
- **Cashier name is fixed to "Admin"** on sales, stock movements and receipts, and the payment method is always "Cash".
- **Multi-item checkout is not all-or-nothing.** If a later line fails (for example, stock changed meanwhile), earlier lines of the same checkout stay recorded; the app shows an error and refreshes the stock list.
- **RFID hardware feedback is one-way.** See the note under *Hardware Used*. The default serial port is `COM3` (`config.py`) - pick the right one on the RFID page.
- **Restore** has no automatic safety copy of the data it replaces and needs an app restart.
- **Windows-focused:** the desktop-shortcut feature is Windows-only, and the project has been run on Windows only.
- Records created by earlier builds (other than the demo seed) were stamped in UTC rather than local time.

---

## Future Improvements

- [ ] Multi-user login with per-role permissions (the `users`/`auth` groundwork already exists)
- [ ] Barcode scanner support alongside RFID
- [ ] Cloud sync / multi-branch support
- [ ] Purchase order & supplier reordering workflow
- [ ] Customer-facing receipt printing
- [ ] Dark/Light theme auto-switching based on OS setting
- [ ] Automated database backups
- [ ] Unit test suite for controllers and services

---

## License

This project is provided as-is for educational and small-business use. Add your preferred license here — for example:

```
MIT License

Copyright (c) 2026

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.
```

---

## Credits

- **Application design & development:** Khaata IQ team
- **GUI Framework:** [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) by Tom Schimansky
- **RFID Library:** [MFRC522](https://github.com/miguelbalboa/rfid) by Miguel Balboa
- **Charts:** [Matplotlib](https://matplotlib.org/)
- **PDF Generation:** [ReportLab](https://www.reportlab.com/)
- **Excel Generation:** [openpyxl](https://openpyxl.readthedocs.io/)

---

<p align="center">Built for small retail teams who want RFID-speed inventory control without enterprise-software overhead.</p>
