
"""MetaScope main GUI window with Edit, OSINT, Save As, Icon, Drag & Drop, and About Us."""
from __future__ import annotations

import webbrowser
import shutil
import os
import sys
from pathlib import Path
from PIL import Image, ImageTk

# --- Fix for tkinterdnd2 in PyInstaller EXE ---
# This MUST be done before importing tkinterdnd2
if getattr(sys, "frozen", False):
    base_path = sys._MEIPASS
    os.environ["TKDND_LIBRARY"] = os.path.join(
        base_path, "tkinterdnd2", "tkdnd"
    )
    sys.path.append(os.path.join(base_path, "tkinterdnd2"))
# ------------------------------------------------

from tkinterdnd2 import TkinterDnD, DND_FILES
import customtkinter as ctk
from tkinter import filedialog, messagebox

from src.core.dispatcher import Dispatcher
from src.utils.excel_exporter import export_to_excel


# ------------------------------------------------
# Appearance
# ------------------------------------------------

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

COLOR_BG_MAIN = "#0B1120"
COLOR_BG_PANEL = "#111827"
COLOR_BG_ROW = "#1F2937"

COLOR_ACCENT_BLUE = "#3B82F6"
COLOR_ACCENT_RED = "#EF4444"
COLOR_ACCENT_ORANGE = "#F59E0B"
COLOR_ACCENT_GREEN = "#22C55E"
COLOR_ACCENT_PURPLE = "#8B5CF6"

COLOR_TEXT_MAIN = "#F3F4F6"
COLOR_TEXT_MUTED = "#9CA3AF"

APP_NAME = "MetaScope"
APP_VERSION = "1.0.0"
DEVELOPER_NAME = "LorinBuilds"
GITHUB_URL = "https://github.com/LorinBuilds/MetaScope"


# ------------------------------------------------
# Window Icon
# ------------------------------------------------

def set_window_icon(window):
    """Sets the MetaScope icon in Python and PyInstaller environments."""

    if getattr(sys, "frozen", False):
        base_path = sys._MEIPASS
    else:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        base_path = os.path.abspath(
            os.path.join(current_dir, "..", "..")
        )

    assets_dir = os.path.join(base_path, "assets", "icons")

    ico_path = os.path.join(
        assets_dir, "MetaScope_Main_Logo.ico"
    )
    png_path = os.path.join(
        assets_dir, "MetaScope_Main_Logo.png"
    )

    try:
        if os.path.exists(ico_path):
            window.iconbitmap(ico_path)

        elif os.path.exists(png_path):
            img = Image.open(png_path).convert("RGB")
            img = img.resize(
                (64, 64),
                Image.Resampling.LANCZOS
            )

            window._icon_image = ImageTk.PhotoImage(img)
            window.iconphoto(True, window._icon_image)

    except Exception as e:
        print(f"Failed to set icon: {e}")


# ------------------------------------------------
# Help Dialog
# ------------------------------------------------

class HelpDialog(ctk.CTkToplevel):

    def __init__(self, parent):
        super().__init__(parent)

        self.title("How to Use MetaScope")
        self.geometry("600x500")
        self.attributes("-topmost", True)
        self.grab_set()

        self.configure(fg_color=COLOR_BG_MAIN)
        set_window_icon(self)

        help_text = """
        Welcome to MetaScope!

        1. Open a File:
           - Click "Open File..." or Drag & Drop a file.

        2. Read Metadata:
           - Metadata is automatically extracted.

        3. Edit Metadata:
           - Double-click on actual metadata tags
             (e.g., Artist, Date, Author) to edit them.
           - System properties (Size, SHA-256,
             Analysis results) are read-only.

        4. Strip & Save As:
           - Completely removes ALL metadata
             and saves as a new file.
           - Note: Stripping videos requires FFmpeg
             to be installed on your system.

        5. Save As (Ctrl+S):
           - Saves a copy with your edits.

        6. Remove Metadata:
           - Strips metadata from the current file
             (overwrites).

        7. Export to Excel:
           - Saves the extracted data into an .xlsx file.
        """

        textbox = ctk.CTkTextbox(
            self,
            width=550,
            height=400,
            font=("Segoe UI", 13),
            fg_color=COLOR_BG_PANEL,
            text_color=COLOR_TEXT_MAIN
        )

        textbox.pack(
            padx=20,
            pady=20,
            fill="both",
            expand=True
        )

        textbox.insert("0.0", help_text)
        textbox.configure(state="disabled")


# ------------------------------------------------
# About Us Dialog
# ------------------------------------------------

class AboutDialog(ctk.CTkToplevel):

    def __init__(self, parent):
        super().__init__(parent)

        self.title("About MetaScope")
        self.geometry("440x370")
        self.resizable(False, False)
        self.configure(fg_color=COLOR_BG_MAIN)

        self.attributes("-topmost", True)
        self.grab_set()

        set_window_icon(self)

        # App name
        ctk.CTkLabel(
            self,
            text=APP_NAME,
            font=("Segoe UI", 30, "bold"),
            text_color=COLOR_ACCENT_BLUE
        ).pack(pady=(30, 5))

        # Description
        ctk.CTkLabel(
            self,
            text="Security & Metadata Analyzer",
            font=("Segoe UI", 13),
            text_color=COLOR_TEXT_MUTED
        ).pack(pady=(0, 20))

        # Developer
        ctk.CTkLabel(
            self,
            text="Developed by",
            font=("Segoe UI", 12),
            text_color=COLOR_TEXT_MUTED
        ).pack(pady=(5, 2))

        ctk.CTkLabel(
            self,
            text=DEVELOPER_NAME,
            font=("Segoe UI", 20, "bold"),
            text_color=COLOR_TEXT_MAIN
        ).pack(pady=2)

        # GitHub link
        github_link = ctk.CTkLabel(
            self,
            text="GitHub: LorinBuilds/MetaScope",
            font=("Segoe UI", 13, "underline"),
            text_color=COLOR_ACCENT_BLUE,
            cursor="hand2"
        )

        github_link.pack(pady=12)

        github_link.bind(
            "<Button-1>",
            lambda event: webbrowser.open_new(GITHUB_URL)
        )

        # Version
        ctk.CTkLabel(
            self,
            text=f"Version {APP_VERSION}",
            font=("Segoe UI", 12),
            text_color=COLOR_TEXT_MUTED
        ).pack(pady=(10, 3))

        # License
        ctk.CTkLabel(
            self,
            text="© 2026 LorinBuilds | MIT License",
            font=("Segoe UI", 11),
            text_color=COLOR_TEXT_MUTED
        ).pack(pady=5)

        # Close button
        ctk.CTkButton(
            self,
            text="Close",
            width=120,
            command=self.destroy,
            fg_color=COLOR_ACCENT_BLUE,
            hover_color="#2563EB"
        ).pack(pady=18)


# ------------------------------------------------
# Edit Metadata Dialog
# ------------------------------------------------

class EditDialog(ctk.CTkToplevel):

    def __init__(
        self,
        parent,
        category: str,
        key: str,
        current_value: str,
        on_save
    ):
        super().__init__(parent)

        self.title("Edit Metadata")
        self.geometry("450x200")
        self.resizable(False, False)

        self.configure(fg_color=COLOR_BG_MAIN)
        self.attributes("-topmost", True)
        self.grab_set()

        set_window_icon(self)

        self.on_save = on_save
        self.key = key

        ctk.CTkLabel(
            self,
            text=f"Category: {category}",
            font=("Segoe UI", 12, "bold"),
            text_color=COLOR_TEXT_MAIN
        ).pack(
            pady=(15, 5),
            padx=20,
            anchor="w"
        )

        ctk.CTkLabel(
            self,
            text=f"Key: {key}",
            font=("Segoe UI", 12),
            text_color=COLOR_TEXT_MUTED
        ).pack(
            pady=0,
            padx=20,
            anchor="w"
        )

        self.entry = ctk.CTkEntry(
            self,
            width=400,
            fg_color=COLOR_BG_PANEL,
            border_color=COLOR_ACCENT_BLUE
        )

        self.entry.insert(0, current_value)
        self.entry.pack(pady=15, padx=20)

        btn_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        btn_frame.pack(
            fill="x",
            padx=20,
            pady=5
        )

        ctk.CTkButton(
            btn_frame,
            text="Cancel",
            width=100,
            fg_color="#4B5563",
            hover_color="#374151",
            command=self.destroy
        ).pack(side="right", padx=5)

        ctk.CTkButton(
            btn_frame,
            text="Save",
            width=100,
            fg_color=COLOR_ACCENT_GREEN,
            hover_color="#16A34A",
            command=self._save
        ).pack(side="right", padx=5)

    def _save(self):
        self.on_save(self.key, self.entry.get())
        self.destroy()


# ------------------------------------------------
# Main Application Window
# ------------------------------------------------

class MainWindow(ctk.CTk, TkinterDnD.DnDWrapper):

    def __init__(self) -> None:
        super().__init__()

        set_window_icon(self)

        self.TkdndVersion = TkinterDnD._require(self)

        self.title("MetaScope - Security Analyzer")
        self.geometry("1150x750")
        self.minsize(950, 550)

        self.configure(fg_color=COLOR_BG_MAIN)

        self.dispatcher = Dispatcher()

        self.current_file: str | None = None
        self.current_metadata: dict = {}

        self._build_ui()

        self.bind(
            "<Control-s>",
            lambda e: self.on_save_as()
        )

        self.bind(
            "<Control-o>",
            lambda e: self.on_open()
        )

        self.drop_target_register(DND_FILES)
        self.dnd_bind("<<Drop>>", self.on_drop)

    # ------------------------------------------------
    # Build Main UI
    # ------------------------------------------------

    def _build_ui(self) -> None:

        toolbar = ctk.CTkFrame(
            self,
            fg_color=COLOR_BG_PANEL,
            corner_radius=10
        )

        toolbar.pack(
            fill="x",
            padx=12,
            pady=(12, 6)
        )

        btn_cfg = {
            "width": 110,
            "height": 35,
            "corner_radius": 8,
            "font": ("Segoe UI", 12, "bold")
        }

        ctk.CTkButton(
            toolbar,
            text="Open (Ctrl+O)",
            command=self.on_open,
            fg_color=COLOR_ACCENT_BLUE,
            hover_color="#2563EB",
            **btn_cfg
        ).pack(side="left", padx=4, pady=8)

        ctk.CTkButton(
            toolbar,
            text="Read Metadata",
            command=self.on_read,
            fg_color=COLOR_ACCENT_BLUE,
            hover_color="#2563EB",
            **btn_cfg
        ).pack(side="left", padx=4, pady=8)

        ctk.CTkButton(
            toolbar,
            text="Save As (Ctrl+S)",
            command=self.on_save_as,
            fg_color=COLOR_ACCENT_ORANGE,
            hover_color="#D97706",
            **btn_cfg
        ).pack(side="left", padx=4, pady=8)

        ctk.CTkButton(
            toolbar,
            text="Strip & Save As",
            command=self.on_strip_and_save,
            fg_color=COLOR_ACCENT_PURPLE,
            hover_color="#7C3AED",
            **btn_cfg
        ).pack(side="left", padx=4, pady=8)

        ctk.CTkButton(
            toolbar,
            text="Remove Metadata",
            command=self.on_remove,
            fg_color=COLOR_ACCENT_RED,
            hover_color="#DC2626",
            **btn_cfg
        ).pack(side="left", padx=4, pady=8)

        ctk.CTkButton(
            toolbar,
            text="Export to Excel",
            command=self.on_export,
            fg_color=COLOR_ACCENT_GREEN,
            hover_color="#16A34A",
            **btn_cfg
        ).pack(side="right", padx=4, pady=8)

        # Help button
        ctk.CTkButton(
            toolbar,
            text="❓ Help",
            command=lambda: HelpDialog(self),
            fg_color="#4B5563",
            hover_color="#374151",
            **btn_cfg
        ).pack(side="right", padx=4, pady=8)

        # About Us button
        ctk.CTkButton(
            toolbar,
            text="About Us",
            command=lambda: AboutDialog(self),
            fg_color=COLOR_ACCENT_PURPLE,
            hover_color="#7C3AED",
            **btn_cfg
        ).pack(side="right", padx=4, pady=8)

        # File label
        self.file_label = ctk.CTkLabel(
            self,
            text="No file selected (Drag & Drop a file here)",
            anchor="w",
            font=("Segoe UI", 13, "bold"),
            text_color=COLOR_ACCENT_BLUE
        )

        self.file_label.pack(
            fill="x",
            padx=16,
            pady=(0, 8)
        )

        # OSINT section
        self.osint_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        ctk.CTkLabel(
            self.osint_frame,
            text="🔎 OSINT Reverse Image Search:",
            font=("Segoe UI", 12, "bold"),
            text_color=COLOR_TEXT_MAIN
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            self.osint_frame,
            text="Google Lens",
            width=100,
            fg_color="#4285F4",
            hover_color="#3367D6",
            command=lambda: webbrowser.open(
                "https://lens.google.com/"
            )
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            self.osint_frame,
            text="Yandex",
            width=100,
            fg_color="#EF4444",
            hover_color="#DC2626",
            command=lambda: webbrowser.open(
                "https://yandex.com/images/"
            )
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            self.osint_frame,
            text="TinEye",
            width=100,
            fg_color="#008080",
            hover_color="#006666",
            command=lambda: webbrowser.open(
                "https://tineye.com/"
            )
        ).pack(side="left", padx=5)

        # Metadata results
        self.metadata_frame = ctk.CTkScrollableFrame(
            self,
            label_text="Analysis Results (Double-click a value to edit)",
            fg_color=COLOR_BG_PANEL,
            label_fg_color=COLOR_BG_PANEL,
            label_text_color=COLOR_TEXT_MAIN
        )

        self.metadata_frame.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=6
        )

        # Status bar
        self.status = ctk.CTkLabel(
            self,
            text="Ready",
            anchor="w",
            text_color=COLOR_TEXT_MUTED
        )

        self.status.pack(
            fill="x",
            side="bottom",
            padx=16,
            pady=(6, 12)
        )

    # ------------------------------------------------
    # Drag & Drop
    # ------------------------------------------------

    def on_drop(self, event) -> None:

        file_path = event.data

        if file_path.startswith("{") and file_path.endswith("}"):
            file_path = file_path[1:-1]

        self.current_file = file_path

        self.file_label.configure(
            text=f"File: {self.current_file}",
            text_color=COLOR_TEXT_MAIN
        )

        self.on_read()

    # ------------------------------------------------
    # Open File
    # ------------------------------------------------

    def on_open(self) -> None:

        patterns = " ".join(
            f"*{ext}"
            for ext in self.dispatcher.supported_extensions()
        )

        path = filedialog.askopenfilename(
            title="Select a file",
            filetypes=[
                ("Supported files", patterns),
                ("All files", "*.*")
            ]
        )

        if not path:
            return

        self.current_file = path

        self.file_label.configure(
            text=f"File: {self.current_file}",
            text_color=COLOR_TEXT_MAIN
        )

        self.on_read()

    # ------------------------------------------------
    # Read Metadata
    # ------------------------------------------------

    def on_read(self) -> None:

        if not self.current_file:
            return

        try:
            handler = self.dispatcher.get_handler(
                self.current_file
            )

            metadata = handler.read_metadata(
                self.current_file
            )

        except Exception as exc:
            messagebox.showerror("Error", str(exc))
            return

        self.current_metadata = metadata

        if self.current_file.lower().endswith(
            (
                ".jpg",
                ".jpeg",
                ".png",
                ".webp",
                ".tiff",
                ".heic",
                ".heif"
            )
        ):
            self.osint_frame.pack(
                fill="x",
                padx=16,
                pady=6,
                after=self.file_label
            )

        else:
            self.osint_frame.pack_forget()

        self._render_categorized_metadata(metadata)

        total_items = sum(
            len(v)
            for v in metadata.values()
            if isinstance(v, dict)
        )

        self.status.configure(
            text=f"Loaded {total_items} data points"
        )

    # ------------------------------------------------
    # Render Metadata
    # ------------------------------------------------

    def _render_categorized_metadata(self, metadata: dict) -> None:

        for widget in self.metadata_frame.winfo_children():
            widget.destroy()

        if not metadata:
            ctk.CTkLabel(
                self.metadata_frame,
                text="No metadata found.",
                text_color=COLOR_TEXT_MUTED
            ).pack(pady=20)

            return

        read_only_categories = [
            "File Info",
            "Security & Forensics",
            "EXIF Analysis",
            "Audio Properties",
            "Video Properties",
            "Document Info"
        ]

        for category, data in metadata.items():

            if not isinstance(data, dict):
                continue

            cat_header = ctk.CTkLabel(
                self.metadata_frame,
                text=f"📁 {category}",
                font=("Segoe UI", 14, "bold"),
                text_color=COLOR_ACCENT_BLUE,
                anchor="w"
            )

            cat_header.pack(
                fill="x",
                pady=(15, 5),
                padx=5
            )

            for key, value in data.items():

                row = ctk.CTkFrame(
                    self.metadata_frame,
                    fg_color=COLOR_BG_ROW,
                    corner_radius=6
                )

                row.pack(
                    fill="x",
                    pady=2,
                    padx=10
                )

                key_lbl = ctk.CTkLabel(
                    row,
                    text=str(key),
                    width=200,
                    anchor="w",
                    font=("Segoe UI", 12, "bold"),
                    text_color=COLOR_TEXT_MAIN
                )

                key_lbl.pack(
                    side="left",
                    padx=10,
                    pady=6
                )

                str_val = str(value)

                is_url = (
                    str_val.startswith("http://")
                    or str_val.startswith("https://")
                )

                if is_url:

                    val_lbl = ctk.CTkLabel(
                        row,
                        text="🗺️ Open in Google Maps",
                        anchor="w",
                        text_color="#60A5FA",
                        cursor="hand2",
                        font=("Segoe UI", 12, "underline")
                    )

                    val_lbl.bind(
                        "<Button-1>",
                        lambda e, url=str_val: self._open_url(url)
                    )

                else:

                    val_lbl = ctk.CTkLabel(
                        row,
                        text=str_val,
                        anchor="w",
                        justify="left",
                        wraplength=600,
                        font=("Consolas", 12),
                        text_color=COLOR_TEXT_MUTED
                    )

                val_lbl.pack(
                    side="left",
                    fill="x",
                    expand=True,
                    padx=10
                )

                if category not in read_only_categories and not is_url:

                    edit_action = lambda e, c=category, k=str(key), v=str_val: (
                        self._open_edit_dialog(c, k, v)
                    )

                    row.bind(
                        "<Double-Button-1>",
                        edit_action
                    )

                    key_lbl.bind(
                        "<Double-Button-1>",
                        edit_action
                    )

                    val_lbl.bind(
                        "<Double-Button-1>",
                        edit_action
                    )

                    key_lbl.configure(cursor="hand2")
                    val_lbl.configure(cursor="hand2")

    # ------------------------------------------------
    # Open URL
    # ------------------------------------------------

    def _open_url(self, url: str) -> None:
        webbrowser.open_new(url)

    # ------------------------------------------------
    # Edit Metadata
    # ------------------------------------------------

    def _open_edit_dialog(
        self,
        category: str,
        key: str,
        current_value: str
    ) -> None:

        def on_save(target_key: str, new_value: str):

            if new_value == current_value:
                return

            try:
                handler = self.dispatcher.get_handler(
                    self.current_file
                )

                success = handler.edit_metadata(
                    self.current_file,
                    {target_key: new_value}
                )

                if success:

                    self.status.configure(
                        text=f"Updated {target_key} successfully."
                    )

                    self.on_read()

                else:

                    messagebox.showerror(
                        "Error",
                        "Failed to save metadata. "
                        "The format might be read-only."
                    )

            except Exception as exc:

                messagebox.showerror(
                    "Error",
                    f"Edit failed:\n{exc}"
                )

        EditDialog(
            self,
            category,
            key,
            current_value,
            on_save
        )

    # ------------------------------------------------
    # Save As
    # ------------------------------------------------

    def on_save_as(self) -> None:

        if not self.current_file:
            return

        original_path = Path(self.current_file)

        suggested_name = (
            f"{original_path.stem}_edited"
            f"{original_path.suffix}"
        )

        new_path = filedialog.asksaveasfilename(
            title="Save As New File",
            initialfile=suggested_name,
            defaultextension=original_path.suffix,
            filetypes=[
                (
                    f"*{original_path.suffix}",
                    f"*{original_path.suffix}"
                ),
                ("All files", "*.*")
            ]
        )

        if not new_path:
            return

        try:
            shutil.copy2(
                self.current_file,
                new_path
            )

            self.current_file = new_path

            self.file_label.configure(
                text=f"File: {self.current_file}"
            )

            self.status.configure(
                text=f"Saved new copy to: {new_path}"
            )

            messagebox.showinfo(
                "Success",
                f"File successfully saved as:\n{new_path}"
            )

        except Exception as exc:

            messagebox.showerror(
                "Error",
                f"Failed to save file:\n{exc}"
            )

    # ------------------------------------------------
    # Strip & Save As
    # ------------------------------------------------

    def on_strip_and_save(self) -> None:

        if not self.current_file:
            return

        original_path = Path(self.current_file)

        suggested_name = (
            f"{original_path.stem}_stripped"
            f"{original_path.suffix}"
        )

        new_path = filedialog.asksaveasfilename(
            title="Strip & Save As",
            initialfile=suggested_name,
            defaultextension=original_path.suffix,
            filetypes=[
                (
                    f"*{original_path.suffix}",
                    f"*{original_path.suffix}"
                ),
                ("All files", "*.*")
            ]
        )

        if not new_path:
            return

        try:
            shutil.copy2(
                self.current_file,
                new_path
            )

            handler = self.dispatcher.get_handler(new_path)

            ok = handler.remove_metadata(new_path)

            if ok:

                self.current_file = new_path

                self.file_label.configure(
                    text=f"File: {self.current_file}"
                )

                self.status.configure(
                    text=f"Stripped and saved to: {new_path}"
                )

                messagebox.showinfo(
                    "Success",
                    f"Metadata stripped and saved to:\n{new_path}"
                )

                self.on_read()

            else:

                messagebox.showerror(
                    "Error",
                    "Failed to strip metadata.\n\n"
                    "Note: Video stripping requires 'ffmpeg' "
                    "to be installed. Make sure the file is "
                    "not locked by another program."
                )

        except Exception as exc:

            messagebox.showerror(
                "Error",
                f"Failed to strip and save:\n{exc}"
            )

    # ------------------------------------------------
    # Remove Metadata
    # ------------------------------------------------

    def on_remove(self) -> None:

        if not self.current_file:
            return

        confirmed = messagebox.askyesno(
            "Confirm",
            "Remove all metadata from the CURRENT file? "
            "This cannot be undone."
        )

        if not confirmed:
            return

        try:
            ok = self.dispatcher.get_handler(
                self.current_file
            ).remove_metadata(self.current_file)

            if ok:

                self.current_metadata = {}

                self._render_categorized_metadata({})

                self.status.configure(
                    text="Metadata removed"
                )

                messagebox.showinfo(
                    "Success",
                    "Metadata removed successfully."
                )

            else:

                messagebox.showerror(
                    "Error",
                    "Failed to strip metadata.\n\n"
                    "Note: Video stripping requires "
                    "'ffmpeg' to be installed."
                )

        except Exception as exc:

            messagebox.showerror(
                "Error",
                str(exc)
            )

    # ------------------------------------------------
    # Export to Excel
    # ------------------------------------------------

    def on_export(self) -> None:

        if not self.current_metadata:
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[
                ("Excel", "*.xlsx")
            ]
        )

        if not path:
            return

        try:
            flat_data = {}

            for cat, data in self.current_metadata.items():

                if isinstance(data, dict):

                    for key, value in data.items():

                        flat_data[
                            f"{cat} -> {key}"
                        ] = value

            export_to_excel(
                flat_data,
                path,
                source_file=self.current_file
            )

            self.status.configure(
                text=f"Exported to {path}"
            )

            messagebox.showinfo(
                "Success",
                f"Saved to:\n{path}"
            )

        except Exception as exc:

            messagebox.showerror(
                "Error",
                str(exc)
            )


# ------------------------------------------------
# Application Entry Point
# ------------------------------------------------

def run_app() -> None:

    app = MainWindow()
    app.mainloop()
