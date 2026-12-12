import tkinter as tk
from tkinter import ttk

BG = "#0f172a"      # كحلي غامق
CARD = "#1e293b"
TEXT = "#f8fafc"
BLUE = "#38bdf8"


def apply_style(root):
    """ألوان وشكل البرنامج"""
    root.configure(bg=BG)
    root.geometry("850x700")

    style = ttk.Style(root)
    style.theme_use("clam")  # ثيم بيسمح بتغيير الألوان

    style.configure(".", background=BG, foreground=TEXT, font=("Segoe UI", 11))
    style.configure("TEntry", fieldbackground=CARD, foreground=TEXT,
                    insertcolor=TEXT, padding=5)
    style.configure("TCombobox", fieldbackground=CARD, foreground=TEXT,
                    arrowcolor=TEXT, padding=5)
    style.map("TCombobox", fieldbackground=[("readonly", CARD)],
              foreground=[("readonly", TEXT)])
    style.configure("TButton", background=BLUE, foreground=BG,
                    font=("Segoe UI", 11, "bold"), padding=(14, 6), borderwidth=0)
    style.map("TButton", background=[("active", "#7dd3fc")])
    style.configure("Treeview", background=CARD, fieldbackground=CARD,
                    foreground=TEXT, rowheight=28)
    style.map("Treeview", background=[("selected", "#0369a1")])
    style.configure("Treeview.Heading", background="#334155", foreground=TEXT,
                    font=("Segoe UI", 11, "bold"), padding=6)
    style.map("Treeview.Heading", background=[("active", "#475569")])

    # عنوان فوق الشاشة
    tk.Label(root, text="📚 نظام إدارة المكتبة", bg=BG, fg=BLUE,
             font=("Segoe UI", 20, "bold")).pack(pady=(12, 0))