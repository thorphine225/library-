import hashlib
import hmac
import os
import tkinter as tk
from tkinter import ttk, messagebox

from database import run


def hash_password(password, salt=None):
    """تشفير PBKDF2 مع salt عشوائي"""
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)
    return salt.hex() + ":" + digest.hex()


def check_password(password, stored):
    salt = bytes.fromhex(stored.split(":")[0])
    return hmac.compare_digest(hash_password(password, salt), stored)


def create_demo_users():
    for username, password, role in (("admin", "admin123", "librarian"),
                                     ("member", "member123", "member")):
        if not run("SELECT 1 FROM users WHERE username = ?", (username,)):
            run("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                (username, hash_password(password), role))


class LoginFrame(ttk.Frame):
    def __init__(self, master, on_success):
        super().__init__(master, padding=40)
        self.on_success = on_success
        self.username = tk.StringVar()
        self.password = tk.StringVar()
        for text, var, show in (("اسم المستخدم", self.username, ""),
                                ("كلمة المرور", self.password, "*")):
            ttk.Label(self, text=text).pack(pady=(10, 2))
            entry = ttk.Entry(self, textvariable=var, show=show, width=30)
            entry.pack()
            entry.bind("<Return>", lambda event: self.login())
        ttk.Button(self, text="دخول", command=self.login).pack(pady=20)

    def login(self):
        name = self.username.get().strip()
        rows = run("SELECT password, role FROM users WHERE username = ?", (name,))
        if rows and check_password(self.password.get(), rows[0][0]):
            self.on_success(name, rows[0][1])
        else:
            messagebox.showerror("خطأ", "اسم المستخدم أو كلمة المرور غلط")