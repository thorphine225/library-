import tkinter as tk
from tkinter import ttk

from database import init_db
from theme import apply_style, decorate, CARD, TEXT
from auth import LoginFrame, create_demo_users
from books import BooksFrame
from members import MembersFrame
from borrowings import BorrowingsFrame
from reports import ReportsFrame


def clear(widgets):
    for widget in widgets:
        widget.destroy()


def show_login():
    clear(screen.winfo_children())
    LoginFrame(screen, show_app).pack()


def show_app(username, role):
    clear(screen.winfo_children())
    ttk.Button(screen, text=f"خروج ({username})", command=show_login).pack(anchor="w")
    tabs = ttk.Notebook(screen)
    tabs.pack(fill="both", expand=True)

    # العضو يشوف الكتب بس، أمين المكتبة يشوف كله
    pages = [("الكتب", BooksFrame)]
    if role == "librarian":
        pages += [("الأعضاء", MembersFrame), ("الاستعارة", BorrowingsFrame),
                  ("التقارير", ReportsFrame)]
    holders = []
    for title, _ in pages:
        holder = ttk.Frame(tabs)
        tabs.add(holder, text=title)
        holders.append(holder)

    def open_tab(event=None):
        # بنبني الشاشة من جديد كل مرة عشان البيانات تبقى محدثة
        index = tabs.index("current")
        holder = holders[index]
        clear(holder.winfo_children())
        page = pages[index][1](holder)
        page.pack(fill="both", expand=True)
        decorate(holder)
        if pages[index][1] is BooksFrame:
            page.table.configure(height=7)
            if role == "member":  # إخفاء الإضافة والتعديل والحذف
                for widget in page.winfo_children()[2:]:
                    widget.pack_forget()

    tabs.bind("<<NotebookTabChanged>>", open_tab)


init_db()
create_demo_users()
root = tk.Tk()
root.title("نظام إدارة المكتبة")
apply_style(root)
root.geometry("900x780")
style = ttk.Style(root)
style.configure("TNotebook.Tab", background=CARD, foreground=TEXT, padding=(18, 6))
style.map("TNotebook.Tab", background=[("selected", "#0369a1")])
screen = ttk.Frame(root)
screen.pack(fill="both", expand=True)
show_login()
root.mainloop()