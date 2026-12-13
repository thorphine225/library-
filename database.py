import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "library_tk.db")


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def run(sql, params=()):
    conn = connect()
    try:
        with conn:
            return conn.execute(sql, params).fetchall()
    finally:
        conn.close()


def run_many(commands):
    conn = connect()
    try:
        with conn:
            for sql, params in commands:
                conn.execute(sql, params)
    finally:
        conn.close()


def init_db():
    run("""CREATE TABLE IF NOT EXISTS categories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL UNIQUE)""")
    run("""CREATE TABLE IF NOT EXISTS books (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        author TEXT NOT NULL,
        category_id INTEGER NOT NULL,
        status TEXT NOT NULL DEFAULT 'available',
        FOREIGN KEY (category_id) REFERENCES categories(id))""")
    run("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL,
        role TEXT NOT NULL)""")
    run("""CREATE TABLE IF NOT EXISTS members (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT NOT NULL,
        email TEXT)""")
    run("""CREATE TABLE IF NOT EXISTS borrowings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        book_id INTEGER NOT NULL REFERENCES books(id) ON DELETE CASCADE,
        member_id INTEGER NOT NULL REFERENCES members(id) ON DELETE CASCADE,
        borrow_date TEXT NOT NULL,
        due_date TEXT NOT NULL,
        return_date TEXT)""")

    if run("SELECT COUNT(*) FROM categories")[0][0] == 0:
        for name in ("برمجة", "روايات", "علوم", "تاريخ"):
            run("INSERT INTO categories (name) VALUES (?)", (name,))

    if run("SELECT COUNT(*) FROM members")[0][0] == 0:
        for name, phone in (("أحمد علي", "01000000001"), ("منى حسن", "01000000002")):
            run("INSERT INTO members (name, phone) VALUES (?, ?)", (name, phone))

    run("""INSERT INTO borrowings (book_id, member_id, borrow_date, due_date)
           SELECT id, (SELECT MIN(id) FROM members),
                  date('now', '-20 days'), date('now', '-6 days')
           FROM books WHERE status = 'borrowed' AND id NOT IN
                (SELECT book_id FROM borrowings WHERE return_date IS NULL)""")