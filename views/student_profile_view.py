import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

def calc_age(dob_iso: str) -> int:
    y, m, d = dob_iso.split("-")
    y, m, d = int(y), int(m), int(d)
    today = date.today()
    return today.year - y - ((today.month, today.day) < (m, d))

class StudentProfileView(ttk.Frame):
    def __init__(self, parent, controller, student_id: str):
        super().__init__(parent, padding=16)
        self.controller = controller
        self.student_id = student_id

        header = ttk.Frame(self)
        header.pack(fill="x")
        ttk.Label(header, text="หน้าประวัตินักเรียน", font=("Segoe UI", 16, "bold")).pack(side="left")
        ttk.Button(header, text="Logout", command=self.controller.logout).pack(side="right")

        self.info_lbl = ttk.Label(self, text="", font=("Segoe UI", 10))
        self.info_lbl.pack(anchor="w", pady=(12, 8))

        actions = ttk.Frame(self)
        actions.pack(fill="x", pady=(0, 10))
        ttk.Button(actions, text="ลงทะเบียนเรียน", command=self.open_registration).pack(side="left")

        ttk.Label(self, text="รายวิชาที่ลงแล้วและได้รับเกรดแล้ว", font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(8, 6))

        self.tree = ttk.Treeview(self, columns=("code","name","grade"), show="headings")
        self.tree.heading("code", text="Subject Code")
        self.tree.heading("name", text="Subject Name")
        self.tree.heading("grade", text="Grade")
        self.tree.column("code", width=120, anchor="w")
        self.tree.column("name", width=420, anchor="w")
        self.tree.column("grade", width=80, anchor="center")
        self.tree.pack(fill="both", expand=True)

        self.refresh()

    def refresh(self):
        try:
            st, info, regs = self.controller.get_profile_data(self.student_id)
            name = f"{st['title']} {st['first_name']} {st['last_name']}"
            age = calc_age(st["dob"])
            cur_text = f"{st['curriculum_id']}"
            if info:
                cur_text = f"{info['curriculum_name']} ({info['curriculum_id']}) - {info['department']}"
            self.info_lbl.config(text=f"{name} | อายุ {age} | โรงเรียน: {st['school']} | Email: {st['email']} | หลักสูตร: {cur_text}")

            for i in self.tree.get_children():
                self.tree.delete(i)
            for r in regs:
                g = r["grade"] if r["grade"] is not None else "-"
                self.tree.insert("", "end", values=(r["subject_code"], r["name"], g))
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def open_registration(self):
        try:
            self.controller.open_registration(self.student_id)
        except Exception as e:
            messagebox.showerror("Error", str(e))
