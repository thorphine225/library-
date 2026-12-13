from tkinter import ttk


def make_table(parent, headings):
    """جدول عربي: أول عنوان بيظهر على اليمين"""
    cols = [str(i) for i in range(len(headings))]
    table = ttk.Treeview(parent, columns=cols, show="headings", height=7,
                         displaycolumns=cols[::-1])
    for col, text in zip(cols, headings):
        table.heading(col, text=text)
        table.column(col, anchor="e", width=130)
    table.pack(fill="both", expand=True, pady=5)
    return table


def fill(table, rows, tag=""):
    """أول عمود في كل صف هو id"""
    table.delete(*table.get_children())
    for row in rows:
        table.insert("", "end", iid=str(row[0]), values=row[1:], tags=(tag,))