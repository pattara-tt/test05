import tkinter as tk
from tkinter import ttk, messagebox

class LoginView(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, padding=20)
        self.controller = controller

        title = ttk.Label(self, text="Login", font=("Segoe UI", 18, "bold"))
        title.pack(anchor="w", pady=(0, 10))

        form = ttk.Frame(self)
        form.pack(anchor="w", fill="x")

        ttk.Label(form, text="Email:").grid(row=0, column=0, sticky="w")
        self.email_var = tk.StringVar()
        email_entry = ttk.Entry(form, textvariable=self.email_var, width=40)
        email_entry.grid(row=0, column=1, sticky="w", padx=(10, 0))
        email_entry.focus()

        btn = ttk.Button(form, text="Login", command=self.on_login)
        btn.grid(row=0, column=2, padx=(10, 0))

        self.bind_all("<Return>", lambda e: self.on_login())

    def on_login(self):
        try:
            self.controller.login(self.email_var.get())
        except Exception as e:
            messagebox.showerror("Login Failed", str(e))
