from datetime import date, timedelta
from tkinter import ttk, messagebox

from database import run, run_many
from ui import make_table, fill

LOAN_DAYS = 14


class BorrowingsFrame(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=10)
        # الكتب المتاحة بس هي اللي بتظهر
        self.books = {f"{i} - {t}": i for i, t in
                      run("SELECT id, title FROM books WHERE status = 'available'")}
        self.members = {f"{i} - {n}": i for i, n in run("SELECT id, name FROM members")}
        ttk.Label(self, text="الكتاب").pack(anchor="e")
        self.book = ttk.Combobox(self, values=list(self.books), state="readonly")
        self.book.pack(fill="x")
        ttk.Label(self, text="العضو").pack(anchor="e")
        self.member = ttk.Combobox(self, values=list(self.members), state="readonly")
        self.member.pack(fill="x")
        ttk.Button(self, text="استعارة", command=self.borrow).pack(pady=6)
        self.table = make_table(self, ("الكتاب", "العضو", "تاريخ الاستعارة", "الاستحقاق"))
        ttk.Button(self, text="إرجاع المحدد", command=self.give_back).pack(pady=6)
        fill(self.table, run("""SELECT br.id, b.title, m.name, br.borrow_date, br.due_date
            FROM borrowings br JOIN books b ON b.id = br.book_id
            JOIN members m ON m.id = br.member_id WHERE br.return_date IS NULL"""))

    def refresh(self):
        master = self.master
        self.destroy()
        BorrowingsFrame(master).pack(fill="both", expand=True)

    def borrow(self):
        book_id = self.books.get(self.book.get())
        member_id = self.members.get(self.member.get())
        if not book_id or not member_id:
            messagebox.showwarning("تنبيه", "اختار الكتاب والعضو")
            return
        if run("SELECT status FROM books WHERE id = ?", (book_id,))[0][0] != "available":
            messagebox.showerror("خطأ", "الكتاب مش متاح")
            return
        today = date.today()
        run_many([
            ("""INSERT INTO borrowings (book_id, member_id, borrow_date, due_date)
                VALUES (?, ?, ?, ?)""",
             (book_id, member_id, str(today), str(today + timedelta(days=LOAN_DAYS)))),
            ("UPDATE books SET status = 'borrowed' WHERE id = ?", (book_id,))])
        self.refresh()

    def give_back(self):
        if not self.table.selection():
            messagebox.showwarning("تنبيه", "اختار استعارة من الجدول")
            return
        borrowing_id = int(self.table.selection()[0])
        run_many([
            ("""UPDATE books SET status = 'available' WHERE id =
                (SELECT book_id FROM borrowings WHERE id = ?)""", (borrowing_id,)),
            ("UPDATE borrowings SET return_date = ? WHERE id = ?",
             (str(date.today()), borrowing_id))])
        self.refresh()