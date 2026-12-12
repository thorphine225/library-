import os
import sqlite3

# ملف قاعدة البيانات جنب ملفات الكود
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "library_tk.db")


def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")  # تفعيل المفتاح الأجنبي
    return conn


def run(sql, params=()):
    """تنفذ أمر واحد، تحفظه، وترجع النتايج"""
    conn = connect()
    try:
        with conn:
            return conn.execute(sql, params).fetchall()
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

    # بيانات تجريبية أول مرة بس
    if run("SELECT COUNT(*) FROM categories")[0][0] == 0:
        for name in ("برمجة", "روايات", "علوم", "تاريخ"):
            run("INSERT INTO categories (name) VALUES (?)", (name,))

    if run("SELECT COUNT(*) FROM books")[0][0] == 0:
        samples = [
            ("Python Basics", "John Doe", "برمجة", "available"),
            ("Clean Code", "Robert C. Martin", "برمجة", "borrowed"),
            ("Flask Web Dev", "Miguel Grinberg", "برمجة", "available"),
            ("الأيام", "طه حسين", "روايات", "available"),
            ("اللص والكلاب", "نجيب محفوظ", "روايات", "borrowed"),
            ("أولاد حارتنا", "نجيب محفوظ", "روايات", "available"),
            ("A Brief History of Time", "Stephen Hawking", "علوم", "available"),
            ("Cosmos", "Carl Sagan", "علوم", "available"),
            ("مقدمة ابن خلدون", "ابن خلدون", "تاريخ", "available"),
        ]
        for title, author, category, status in samples:
            run("""INSERT INTO books (title, author, category_id, status)
                   VALUES (?, ?, (SELECT id FROM categories WHERE name = ?), ?)""",
                (title, author, category, status))