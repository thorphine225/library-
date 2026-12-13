import tkinter as tk
from tkinter import ttk, messagebox

from database import run
from ui import make_table, fill


class MembersFrame(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=10)
        self.table = make_table(self, ("الاسم", "الموبايل", "الإيميل"))
        self.table.bind("<<TreeviewSelect>>", self.fill_form)
        self.vars = []
        for text in ("الاسم", "الموبايل", "الإيميل (اختياري)"):
            var = tk.StringVar()
            ttk.Label(self, text=text).pack(anchor="e")
            ttk.Entry(self, textvariable=var, justify="right").pack(fill="x")
            self.vars.append(var)
        buttons = ttk.Frame(self)
        buttons.pack(pady=8)
        for text, command in (("إضافة", self.add), ("تعديل", self.update_member),
                              ("حذف", self.delete)):
            ttk.Button(buttons, text=text, command=command).pack(side="right", padx=4)
        self.load()

    def load(self):
        fill(self.table, run("SELECT id, name, phone, IFNULL(email, '') FROM members"))

    def selected(self):
        if not self.table.selection():
            messagebox.showwarning("تنبيه", "اختار عضو الأول")
            return None
        return int(self.table.selection()[0])

    def fill_form(self, event=None):
        if self.table.selection():
            member_id = int(self.table.selection()[0])
            row = run("SELECT name, phone, email FROM members WHERE id = ?", (member_id,))[0]
            for var, value in zip(self.vars, row):
                var.set(value or "")

    def read(self):
        name, phone, email = (v.get().strip() for v in self.vars)
        if not name:
            error = "اكتب اسم العضو"
        elif not (phone.isdigit() and 10 <= len(phone) <= 15):
            error = "الموبايل لازم أرقام بس، من 10 لـ 15 رقم"
        elif email and "@" not in email:
            error = "الإيميل مش صحيح"
        else:
            return name, phone, email
        messagebox.showwarning("تنبيه", error)

    def add(self):
        data = self.read()
        if data:
            run("INSERT INTO members (name, phone, email) VALUES (?, ?, ?)", data)
            self.load()

    def update_member(self):
        member_id = self.selected()
        data = self.read() if member_id else None
        if data:
            run("UPDATE members SET name = ?, phone = ?, email = ? WHERE id = ?",
                (*data, member_id))
            self.load()

    def delete(self):
        member_id = self.selected()
        if not member_id:
            return
        if run("SELECT 1 FROM borrowings WHERE member_id = ? AND return_date IS NULL",
               (member_id,)):
            messagebox.showerror("خطأ", "العضو عنده كتاب لسه مرجعوش")
        elif messagebox.askyesno("تأكيد", "تحذف العضو وسجله؟"):
            run("DELETE FROM members WHERE id = ?", (member_id,))
            self.load()