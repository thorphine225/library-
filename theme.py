import tkinter as tk
from tkinter import ttk

BG = "#0f172a"      # خلفية كحلي غامق
CARD = "#1e293b"    # لون الكروت
LINE = "#334155"    # لون الحدود
TEXT = "#f8fafc"
MUTED = "#94a3b8"
BLUE = "#38bdf8"

# لون كل زرار: (اللون العادي، لونه لما الماوس ييجي عليه، لون الكلام)
BUTTONS = {
    "إضافة": ("#22c55e", "#4ade80", "#052e16"),
    "تعديل": ("#facc15", "#fde047", "#422006"),
    "حذف": ("#ef4444", "#f87171", "#ffffff"),
    "مسح الخانات": ("#a855f7", "#c084fc", "#ffffff"),
}


def apply_style(root):
    """ألوان وشكل البرنامج"""
    root.configure(bg=BG)
    root.geometry("900x720")

    style = ttk.Style(root)
    style.theme_use("clam")

    # بنخلي الحدود هادية بدل الأبيض
    style.configure(".", background=BG, foreground=TEXT, font=("Segoe UI", 11),
                    bordercolor=LINE, lightcolor=LINE, darkcolor=LINE)

    for name in ("TEntry", "TCombobox"):
        style.configure(name, fieldbackground=CARD, foreground=TEXT, padding=8,
                        insertcolor=TEXT, arrowcolor=BLUE, background=CARD)
        style.map(name, bordercolor=[("focus", BLUE)],
                  lightcolor=[("focus", BLUE)])
    style.map("TCombobox", fieldbackground=[("readonly", CARD)],
              foreground=[("readonly", TEXT)])
    root.option_add("*TCombobox*Listbox.background", CARD)
    root.option_add("*TCombobox*Listbox.foreground", TEXT)

    style.configure("Treeview", background=CARD, fieldbackground=CARD,
                    foreground=TEXT, rowheight=30, borderwidth=0)
    style.map("Treeview", background=[("selected", "#0369a1")])
    style.configure("Treeview.Heading", background=BG, foreground=MUTED,
                    font=("Segoe UI", 11, "bold"), padding=10, relief="flat")
    style.map("Treeview.Heading", background=[("active", LINE)])

    for text, (color, hover, fg) in BUTTONS.items():
        name = f"{text}.TButton"
        style.configure(name, background=color, foreground=fg, padding=(20, 9),
                        font=("Segoe UI", 11, "bold"), borderwidth=0,
                        bordercolor=color, lightcolor=color, darkcolor=color)
        style.map(name, background=[("active", hover)])

    # العنوان
    tk.Label(root, text="📚 نظام إدارة المكتبة", bg=BG, fg=BLUE,
             font=("Segoe UI", 22, "bold")).pack(pady=(14, 0))
    tk.Label(root, text="إدارة الكتب والبحث والتصفية", bg=BG, fg=MUTED,
             font=("Segoe UI", 11)).pack()

    # بعد ما الشاشة تتبني نلون الأزرار وصفوف الكتب
    root.after_idle(lambda: decorate(root))


def decorate(widget):
    for child in widget.winfo_children():
        if isinstance(child, ttk.Button) and child.cget("text") in BUTTONS:
            child.configure(style=f"{child.cget('text')}.TButton", cursor="hand2")
        if isinstance(child, ttk.Treeview):
            child.tag_configure("available", foreground=TEXT)
            child.tag_configure("borrowed", foreground="#f87171")
            child.configure(height=9)  # عشان الأزرار متستخباش
        decorate(child)