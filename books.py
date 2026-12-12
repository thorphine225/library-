import tkinter as tk
from tkinter import ttk, messagebox

from database import init_db, run
from theme import apply_style
ALL = "الكل"
STATUS = {"available": "متاح", "borrowed": "مستعار"}


class BooksFrame(ttk.Frame):
    """شاشة إدارة الكتب والبحث"""

    def __init__(self, master):
        super().__init__(master, padding=10)

        # اسم التصنيف -> رقمه
        rows = run("SELECT id, name FROM categories ORDER BY name")
        self.categories = {name: cid for cid, name in rows}

        self.search_var = tk.StringVar()
        self.filter_var = tk.StringVar(value=ALL)
        self.title_var = tk.StringVar()
        self.author_var = tk.StringVar()
        self.category_var = tk.StringVar()

        self.build_search()
        self.build_table()
        self.build_form()
        self.load_books()

    # ---------- تصميم الشاشة ----------
    def build_search(self):
        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=5)
        ttk.Label(bar, text="بحث:").pack(side="right")
        ttk.Entry(bar, textvariable=self.search_var, justify="right").pack(
            side="right", fill="x", expand=True, padx=5)
        ttk.Label(bar, text="التصنيف:").pack(side="right")
        combo = ttk.Combobox(bar, textvariable=self.filter_var, state="readonly",
                             values=[ALL] + list(self.categories))
        combo.pack(side="right", padx=5)
        # تحديث النتايج مع كل تغيير
        self.search_var.trace_add("write", lambda *args: self.load_books())
        combo.bind("<<ComboboxSelected>>", lambda event: self.load_books())

    def build_table(self):
        columns = ("status", "category", "author", "title")  # من اليمين للشمال
        headings = ("الحالة", "التصنيف", "المؤلف", "الكتاب")
        self.table = ttk.Treeview(self, columns=columns, show="headings", height=12)
        for col, text in zip(columns, headings):
            self.table.heading(col, text=text)
            self.table.column(col, anchor="e", width=150)
        self.table.pack(fill="both", expand=True, pady=5)
        self.table.bind("<<TreeviewSelect>>", self.fill_form)

    def build_form(self):
        form = ttk.Frame(self)
        form.pack(fill="x", pady=5)
        form.columnconfigure(0, weight=1)

        ttk.Label(form, text="اسم الكتاب").grid(row=0, column=1, sticky="e")
        ttk.Entry(form, textvariable=self.title_var, justify="right").grid(
            row=0, column=0, sticky="ew", padx=5, pady=2)
        ttk.Label(form, text="المؤلف").grid(row=1, column=1, sticky="e")
        ttk.Entry(form, textvariable=self.author_var, justify="right").grid(
            row=1, column=0, sticky="ew", padx=5, pady=2)
        ttk.Label(form, text="التصنيف").grid(row=2, column=1, sticky="e")
        ttk.Combobox(form, textvariable=self.category_var, state="readonly",
                     values=list(self.categories)).grid(
            row=2, column=0, sticky="ew", padx=5, pady=2)

        buttons = ttk.Frame(self)
        buttons.pack(pady=5)
        for text, command in (("إضافة", self.add_book), ("تعديل", self.update_book),
                              ("حذف", self.delete_book), ("مسح الخانات", self.clear_form)):
            ttk.Button(buttons, text=text, command=command).pack(side="right", padx=4)

    # ---------- العمليات ----------
    def load_books(self):
        """تعرض الكتب حسب البحث والتصفية مع بعض"""
        word = f"%{self.search_var.get().strip()}%"
        sql = """SELECT books.id, books.status, categories.name,
                        books.author, books.title
                 FROM books JOIN categories ON books.category_id = categories.id
                 WHERE (books.title LIKE ? OR books.author LIKE ?)"""
        params = [word, word]

        if self.filter_var.get() != ALL:
            sql += " AND categories.id = ?"
            params.append(self.categories[self.filter_var.get()])

        self.table.delete(*self.table.get_children())
        for book_id, status, category, author, title in run(sql + " ORDER BY books.id DESC", params):
            self.table.insert("", "end", iid=str(book_id),
                              values=(STATUS.get(status, status), category, author, title), tags=(status,))

    def read_form(self):
        title = self.title_var.get().strip()
        author = self.author_var.get().strip()
        category = self.category_var.get()
        if not title or not author or not category:
            messagebox.showwarning("تنبيه", "املأ كل الخانات")
            return None
        return title, author, self.categories[category]

    def selected_id(self):
        selection = self.table.selection()
        if not selection:
            messagebox.showwarning("تنبيه", "اختار كتاب من الجدول الأول")
            return None
        return int(selection[0])

    def fill_form(self, event=None):
        selection = self.table.selection()
        if selection:
            status, category, author, title = self.table.item(selection[0], "values")
            self.title_var.set(title)
            self.author_var.set(author)
            self.category_var.set(category)

    def clear_form(self):
        self.title_var.set("")
        self.author_var.set("")
        self.category_var.set("")
        self.table.selection_remove(*self.table.selection())

    def add_book(self):
        data = self.read_form()
        if data:
            run("INSERT INTO books (title, author, category_id) VALUES (?, ?, ?)", data)
            self.clear_form()
            self.load_books()

    def update_book(self):
        book_id = self.selected_id()
        if book_id is None:
            return
        data = self.read_form()
        if data:
            run("UPDATE books SET title = ?, author = ?, category_id = ? WHERE id = ?",
                (*data, book_id))
            self.clear_form()
            self.load_books()

    def delete_book(self):
        book_id = self.selected_id()
        if book_id is None:
            return
        status = run("SELECT status FROM books WHERE id = ?", (book_id,))[0][0]
        if status == "borrowed":
            messagebox.showerror("خطأ", "مينفعش تحذف كتاب مستعار")
            return
        if messagebox.askyesno("تأكيد", "متأكد إنك عايز تحذف الكتاب؟"):
            run("DELETE FROM books WHERE id = ?", (book_id,))
            self.clear_form()
            self.load_books()


# تشغيل الشاشة لوحدها للتجربة
if __name__ == "__main__":
    init_db()
    root = tk.Tk()
    root.title("إدارة الكتب")
    root.geometry("750x550")
    apply_style(root)
    BooksFrame(root).pack(fill="both", expand=True)
    root.mainloop()