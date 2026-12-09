import customtkinter as ctk

from utils.theme import Theme
from widgets.sidebar import Sidebar
from widgets.navbar import Navbar
from widgets.searchbar import SearchBar
from widgets.stat_card import StatCard
from widgets.product_table import ProductTable

app = ctk.CTk()

# Theme.initialize() configures ttk.Style() (for Treeview theming),
# which needs a Tk root to already exist - it must run after ctk.CTk()
# creates the root, not before.
Theme.initialize()

app.geometry("1280x720")

Sidebar(app, print).pack(side="left", fill="y")

content = ctk.CTkFrame(app)

content.pack(
    side="left",
    fill="both",
    expand=True,
    padx=20,
    pady=20
)

Navbar(content, "Dashboard").pack(fill="x")

SearchBar(content, print).pack(anchor="w", pady=15)

cards = ctk.CTkFrame(content, fg_color="transparent")

cards.pack(fill="x", pady=10)

StatCard(cards, "Products", "125").pack(side="left", padx=10)
StatCard(cards, "Categories", "18").pack(side="left", padx=10)
StatCard(cards, "Suppliers", "12").pack(side="left", padx=10)
StatCard(cards, "Inventory", "Rs. 2.4M").pack(side="left", padx=10)

table = ProductTable(content)

table.pack(fill="both", expand=True, pady=20)

table.insert("", "end", values=(1, "", "SKU001", "Keyboard", "Logitech", 4500, 5000, 20, "A1"))
table.insert("", "end", values=(2, "", "SKU002", "Mouse", "HP", 2200, 2800, 35, "A2"))

app.mainloop()