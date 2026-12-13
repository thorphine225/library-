from tkinter import ttk

from database import run
from ui import make_table, fill


class ReportsFrame(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=10)
        total, out = run("SELECT COUNT(*), IFNULL(SUM(status='borrowed'), 0) FROM books")[0]
        ttk.Label(self, text=f"عدد الكتب: {total}   |   المستعار: {out}").pack()

        ttk.Label(self, text="الكتب المتأخرة").pack(anchor="e")
        late = make_table(self, ("الكتاب", "العضو", "الاستحقاق", "أيام التأخير"))
        fill(late, run("""SELECT br.id, b.title, m.name, br.due_date,
            CAST(julianday(date('now','localtime')) - julianday(br.due_date) AS INTEGER)
            FROM borrowings br JOIN books b ON b.id = br.book_id
            JOIN members m ON m.id = br.member_id
            WHERE br.return_date IS NULL AND br.due_date < date('now','localtime')"""),
             "borrowed")

        ttk.Label(self, text="الكتب الأكثر استعارة").pack(anchor="e")
        top = make_table(self, ("الكتاب", "عدد مرات الاستعارة"))
        fill(top, run("""SELECT b.id, b.title, COUNT(*) AS times
            FROM borrowings br JOIN books b ON b.id = br.book_id
            GROUP BY b.id ORDER BY times DESC LIMIT 5"""))