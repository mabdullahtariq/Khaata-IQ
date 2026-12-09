import threading

import customtkinter as ctk
from tkinter import messagebox, filedialog

from utils.theme import Theme
from utils.icons import get_icon
from utils.helpers import open_file
from controllers.settings_controller import SettingsController
from services.backup_service import backup_database, restore_database, list_backups
from services.shortcut_service import create_desktop_shortcut
from widgets.toast import show_toast


class SettingsView(ctk.CTkFrame):

    def __init__(self, master):

        super().__init__(
            master,
            fg_color=Theme.BG
        )

        self.controller = SettingsController()

        self.pack(
            fill="both",
            expand=True
        )

        self.build()

    # =====================================================
    # LAYOUT
    # =====================================================

    def build(self):

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=Theme.SPACE_6, pady=(Theme.SPACE_5, 0))

        ctk.CTkLabel(
            header,
            text="Settings",
            font=Theme.PAGE_TITLE
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="Configure Khaata IQ for your business.",
            font=Theme.BODY,
            text_color=Theme.SUBTEXT
        ).pack(anchor="w", pady=(2, 0))

        body = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        body.pack(fill="both", expand=True, padx=Theme.SPACE_6, pady=Theme.SPACE_5)

        self.build_company_section(body)
        self.build_inventory_section(body)
        self.build_export_section(body)
        self.build_backup_section(body)
        self.build_desktop_shortcut_section(body)
        self.build_appearance_section(body)

        ctk.CTkButton(
            body,
            text="Save Settings",
            height=44,
            width=200,
            command=self.save_settings
        ).pack(pady=(Theme.SPACE_2, Theme.SPACE_6))

    def _section(self, parent, title, icon):
        """Creates a consistently-styled card section, matching the
        card language used everywhere else in the app (Dashboard,
        Products, etc) instead of Settings' previous plain/unstyled
        layout."""

        card = ctk.CTkFrame(
            parent,
            fg_color=Theme.CARD,
            corner_radius=Theme.RADIUS_LG,
            border_width=1,
            border_color=Theme.HAIRLINE
        )
        card.pack(fill="x", pady=(0, Theme.SPACE_4))

        header = ctk.CTkFrame(card, fg_color="transparent")
        header.pack(fill="x", padx=Theme.SPACE_5, pady=(Theme.SPACE_4, Theme.SPACE_2))

        ctk.CTkLabel(
            header,
            image=get_icon(icon, color=Theme.PRIMARY, size=18),
            text=""
        ).pack(side="left", padx=(0, Theme.SPACE_2))

        ctk.CTkLabel(
            header,
            text=title,
            font=Theme.SUBHEADING,
            text_color=Theme.TEXT
        ).pack(side="left")

        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="x", padx=Theme.SPACE_5, pady=(0, Theme.SPACE_5))

        return content

    def _field(self, parent, label, placeholder=""):

        ctk.CTkLabel(
            parent,
            text=label,
            font=Theme.SMALL,
            text_color=Theme.SUBTEXT,
            anchor="w"
        ).pack(fill="x", pady=(Theme.SPACE_2, 2))

        entry = ctk.CTkEntry(
            parent,
            placeholder_text=placeholder,
            height=Theme.ENTRY_HEIGHT
        )
        entry.pack(fill="x")

        return entry

    # =====================================================
    # COMPANY INFORMATION
    # =====================================================

    def build_company_section(self, parent):

        content = self._section(parent, "Company Information", "layers")

        ctk.CTkLabel(
            content,
            text="Appears on printed receipts and exported reports.",
            font=Theme.SMALL,
            text_color=Theme.MUTED,
            anchor="w"
        ).pack(fill="x")

        self.company_name = self._field(content, "Company Name", "Khaata IQ")
        self.company_name.insert(0, self.controller.get("company_name", ""))

        self.company_address = self._field(content, "Address", "123 Main Street, City")
        self.company_address.insert(0, self.controller.get("company_address", ""))

        row = ctk.CTkFrame(content, fg_color="transparent")
        row.pack(fill="x")
        row.grid_columnconfigure(0, weight=1)
        row.grid_columnconfigure(1, weight=1)

        phone_box = ctk.CTkFrame(row, fg_color="transparent")
        phone_box.grid(row=0, column=0, sticky="ew", padx=(0, Theme.SPACE_2))
        self.company_phone = self._field(phone_box, "Phone", "+92 300 1234567")
        self.company_phone.insert(0, self.controller.get("company_phone", ""))

        email_box = ctk.CTkFrame(row, fg_color="transparent")
        email_box.grid(row=0, column=1, sticky="ew", padx=(Theme.SPACE_2, 0))
        self.company_email = self._field(email_box, "Email", "store@example.com")
        self.company_email.insert(0, self.controller.get("company_email", ""))

    # =====================================================
    # INVENTORY
    # =====================================================

    def build_inventory_section(self, parent):

        content = self._section(parent, "Inventory", "warning")

        ctk.CTkLabel(
            content,
            text="Default minimum stock level suggested for new products.",
            font=Theme.SMALL,
            text_color=Theme.MUTED,
            anchor="w"
        ).pack(fill="x")

        self.default_min_stock = self._field(
            content, "Default Low Stock Threshold", "5"
        )
        self.default_min_stock.insert(
            0, self.controller.get("default_minimum_stock", "5")
        )

    # =====================================================
    # EXPORT FOLDER
    # =====================================================

    def build_export_section(self, parent):

        content = self._section(parent, "Export Folder", "receipt")

        ctk.CTkLabel(
            content,
            text="Where Reports, Power BI data, and receipts are saved.",
            font=Theme.SMALL,
            text_color=Theme.MUTED,
            anchor="w"
        ).pack(fill="x")

        row = ctk.CTkFrame(content, fg_color="transparent")
        row.pack(fill="x", pady=(Theme.SPACE_2, 0))

        from config import EXPORT_DIR

        self.export_folder = ctk.CTkEntry(
            row,
            height=Theme.ENTRY_HEIGHT,
            placeholder_text=str(EXPORT_DIR)
        )
        self.export_folder.insert(
            0, self.controller.get("export_folder", str(EXPORT_DIR))
        )
        self.export_folder.pack(side="left", fill="x", expand=True, padx=(0, Theme.SPACE_2))

        ctk.CTkButton(
            row,
            text="Browse",
            width=90,
            fg_color="gray30",
            command=self.browse_export_folder
        ).pack(side="left", padx=(0, Theme.SPACE_2))

        ctk.CTkButton(
            row,
            text="Open",
            width=80,
            fg_color="gray30",
            command=self.open_export_folder
        ).pack(side="left")

    def browse_export_folder(self):

        folder = filedialog.askdirectory(title="Choose Export Folder")

        if folder:
            self.export_folder.delete(0, "end")
            self.export_folder.insert(0, folder)

    def open_export_folder(self):

        from pathlib import Path

        path = Path(self.export_folder.get().strip())

        path.mkdir(parents=True, exist_ok=True)

        open_file(path)

    # =====================================================
    # BACKUP & RESTORE
    # =====================================================

    def build_desktop_shortcut_section(self, parent):

        content = self._section(parent, "Desktop Shortcut", "layers")

        ctk.CTkLabel(
            content,
            text="Add a Khaata IQ shortcut to your Windows Desktop.",
            font=Theme.SMALL,
            text_color=Theme.MUTED,
            anchor="w"
        ).pack(fill="x", pady=(0, Theme.SPACE_2))

        self.desktop_shortcut_btn = ctk.CTkButton(
            content,
            text="Add to Desktop",
            command=self.add_to_desktop
        )
        self.desktop_shortcut_btn.pack(anchor="w")

    def add_to_desktop(self):

        self.desktop_shortcut_btn.configure(state="disabled", text="Adding...")

        def worker():

            status, message = create_desktop_shortcut()

            self.after(0, lambda: self._finish_add_to_desktop(status, message))

        threading.Thread(target=worker, daemon=True).start()

    def _finish_add_to_desktop(self, status, message):

        self.desktop_shortcut_btn.configure(state="normal", text="Add to Desktop")

        if status == "error":
            messagebox.showerror("Couldn't Add Shortcut", message)
        else:
            messagebox.showinfo("Desktop Shortcut", message)

    def build_backup_section(self, parent):

        content = self._section(parent, "Backup & Restore", "box")

        backups = list_backups()

        last_backup_text = (
            f"Last backup: {backups[0].name}" if backups
            else "No backups yet."
        )

        self.backup_status = ctk.CTkLabel(
            content,
            text=last_backup_text,
            font=Theme.SMALL,
            text_color=Theme.MUTED,
            anchor="w"
        )
        self.backup_status.pack(fill="x", pady=(0, Theme.SPACE_2))

        row = ctk.CTkFrame(content, fg_color="transparent")
        row.pack(fill="x")

        ctk.CTkButton(
            row,
            text="Backup Now",
            command=self.run_backup
        ).pack(side="left", padx=(0, Theme.SPACE_2))

        ctk.CTkButton(
            row,
            text="Restore From Backup",
            fg_color="gray30",
            command=self.run_restore
        ).pack(side="left")

    def run_backup(self):

        try:
            path = backup_database()

            self.backup_status.configure(
                text=f"Last backup: {path.name}"
            )

            show_toast(self, "Backup created successfully.", kind="success")

        except Exception as e:
            messagebox.showerror("Backup Failed", str(e))

    def run_restore(self):

        path = filedialog.askopenfilename(
            title="Choose a Khaata IQ backup file",
            filetypes=[("Khaata IQ Backup / Database", "*.db")]
        )

        if not path:
            return

        confirm = messagebox.askyesno(
            "Restore Database",
            "This will replace ALL current data with the selected "
            "backup. This cannot be undone.\n\n"
            "Khaata IQ must be restarted after restoring. Continue?",
            icon="warning"
        )

        if not confirm:
            return

        try:
            restore_database(path)

            messagebox.showinfo(
                "Restore Complete",
                "The backup has been restored. Please restart "
                "Khaata IQ now for the changes to take effect."
            )

        except Exception as e:
            messagebox.showerror("Restore Failed", str(e))

    # =====================================================
    # APPEARANCE
    # =====================================================

    def build_appearance_section(self, parent):

        content = self._section(parent, "Appearance", "gear")

        saved_mode = self.controller.get("appearance_mode", "Dark")

        self.appearance = ctk.CTkOptionMenu(
            content,
            values=[
                "Dark",
                "Light",
                "System"
            ],
            command=self.change_theme
        )

        self.appearance.set(saved_mode)

        self.appearance.pack(anchor="w")

    def change_theme(self, mode):

        ctk.set_appearance_mode(mode)

    # =====================================================
    # SAVE
    # =====================================================

    def save_settings(self):

        try:
            min_stock = int(self.default_min_stock.get().strip() or 5)

            if min_stock < 0:
                raise ValueError

        except ValueError:
            messagebox.showerror(
                "Invalid Value",
                "Default Low Stock Threshold must be a whole number "
                "of zero or more."
            )
            return

        self.controller.set("company_name", self.company_name.get().strip())
        self.controller.set("company_address", self.company_address.get().strip())
        self.controller.set("company_phone", self.company_phone.get().strip())
        self.controller.set("company_email", self.company_email.get().strip())
        self.controller.set("default_minimum_stock", str(min_stock))
        self.controller.set("export_folder", self.export_folder.get().strip())
        self.controller.set("appearance_mode", self.appearance.get())

        show_toast(self, "Settings saved successfully.", kind="success")

    def destroy(self):

        self.controller.close()

        super().destroy()
