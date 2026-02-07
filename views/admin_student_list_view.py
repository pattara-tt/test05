import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

def calc_age(dob_iso: str) -> int:
    y, m, d = dob_iso.split("-")
    y, m, d = int(y), int(m), int(d)
    today = date.today()
    age = today.year - y - ((today.month, today.day) < (m, d))
    return age

class AdminStudentListView(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, padding=16)
        self.controller = controller

        header = ttk.Frame(self)
        header.pack(fill="x")

        ttk.Label(header, text="Admin: หน้ารวมนักเรียน", font=("Segoe UI", 16, "bold")).pack(side="left")
        ttk.Button(header, text="Logout", command=self.controller.logout).pack(side="right")

        tools = ttk.Frame(self)
        tools.pack(fill="x", pady=(12, 8))

        self.search_var = tk.StringVar()
        ttk.Label(tools, text="ค้นหา (ชื่อ/นามสกุล):").pack(side="left")
        ttk.Entry(tools, textvariable=self.search_var, width=24).pack(side="left", padx=(8, 12))

        ttk.Label(tools, text="โรงเรียน:").pack(side="left")
        self.school_var = tk.StringVar()
        self.school_cb = ttk.Combobox(tools, textvariable=self.school_var, width=18, state="readonly")
        self.school_cb.pack(side="left", padx=(8, 12))

        ttk.Label(tools, text="เรียงตาม:").pack(side="left")
        self.sort_var = tk.StringVar(value="name")
        sort_cb = ttk.Combobox(tools, textvariable=self.sort_var, width=10, state="readonly",
                               values=["name", "age"])
        sort_cb.pack(side="left", padx=(8, 12))

        ttk.Button(tools, text="Apply", command=self.refresh).pack(side="left")

        actions = ttk.Frame(self)
        actions.pack(fill="x", pady=(8, 10))
        ttk.Button(actions, text="ดูประวัตินักเรียนที่เลือก", command=self.open_selected_profile).pack(side="left")
        ttk.Button(actions, text="รายวิชาในหลักสูตร", command=self.controller.open_subject_list).pack(side="left", padx=(10,0))

        # Table
        self.tree = ttk.Treeview(self, columns=("id","name","age","school","email","curriculum"), show="headings")
        for c, txt, w in [
            ("id","Student ID",110),
            ("name","Name",200),
            ("age","Age",60),
            ("school","School",140),
            ("email","Email",200),
            ("curriculum","Curriculum ID",120),
        ]:
            self.tree.heading(c, text=txt)
            self.tree.column(c, width=w, anchor="w")
        self.tree.pack(fill="both", expand=True)

        self.refresh_schools()
        self.refresh()

    def refresh_schools(self):
        try:
            _students, schools = self.controller.get_student_list_data()
            values = [""] + schools
            self.school_cb["values"] = values
            self.school_cb.set("")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def refresh(self):
        try:
            students, _schools = self.controller.get_student_list_data(
                search=self.search_var.get().strip(),
                school=self.school_var.get().strip(),
                sort_by=self.sort_var.get().strip() or "name"
            )
            for i in self.tree.get_children():
                self.tree.delete(i)
            for st in students:
                name = f"{st['title']} {st['first_name']} {st['last_name']}"
                age = calc_age(st["dob"])
                self.tree.insert("", "end", values=(st["student_id"], name, age, st["school"], st["email"], st["curriculum_id"]))
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def open_selected_profile(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("เลือกก่อน", "กรุณาเลือกรายการนักเรียนในตาราง")
            return
        student_id = self.tree.item(sel[0], "values")[0]
        try:
            self.controller.open_student_profile(student_id)
        except Exception as e:
            messagebox.showerror("Error", str(e))
