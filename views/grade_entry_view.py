import tkinter as tk
from tkinter import ttk, messagebox

GRADES = ["A","B+","B","C+","C","D+","D","F"]

class GradeEntryView(ttk.Frame):
    def __init__(self, parent, controller, subject_code: str):
        super().__init__(parent, padding=16)
        self.controller = controller
        self.subject_code = subject_code

        header = ttk.Frame(self)
        header.pack(fill="x")
        ttk.Label(header, text="Admin: หน้ากรอกเกรด", font=("Segoe UI", 16, "bold")).pack(side="left")
        ttk.Button(header, text="Logout", command=self.controller.logout).pack(side="right")

        self.meta_lbl = ttk.Label(self, text="", foreground="#333")
        self.meta_lbl.pack(anchor="w", pady=(12, 8))

        actions = ttk.Frame(self)
        actions.pack(fill="x", pady=(0, 10))
        ttk.Button(actions, text="บันทึกเกรด", command=self.save).pack(side="left")

        # table + grade editor (ใช้ combobox ต่อแถวด้วย mapping)
        self.tree = ttk.Treeview(self, columns=("sid","name","school","grade"), show="headings")
        self.tree.heading("sid", text="Student ID")
        self.tree.heading("name", text="Name")
        self.tree.heading("school", text="School")
        self.tree.heading("grade", text="Grade")
        self.tree.column("sid", width=120, anchor="w")
        self.tree.column("name", width=240, anchor="w")
        self.tree.column("school", width=160, anchor="w")
        self.tree.column("grade", width=80, anchor="center")
        self.tree.pack(fill="both", expand=True)

        editor = ttk.Frame(self)
        editor.pack(fill="x", pady=(10, 0))
        ttk.Label(editor, text="แก้เกรดของแถวที่เลือก:").pack(side="left")
        self.grade_var = tk.StringVar()
        self.grade_cb = ttk.Combobox(editor, textvariable=self.grade_var, state="readonly", width=8, values=GRADES)
        self.grade_cb.pack(side="left", padx=(8, 10))
        ttk.Button(editor, text="Apply Grade", command=self.apply_grade_to_selected).pack(side="left")

        self.refresh()

    def refresh(self):
        try:
            subj, enrolled, count = self.controller.get_grade_entry_data(self.subject_code)
            self.meta_lbl.config(text=f"วิชา: {subj['subject_code']} - {subj['name']} | ผู้สอน: {subj['instructor_name']} | จำนวนผู้ลงทะเบียน: {count}")
            for i in self.tree.get_children():
                self.tree.delete(i)
            for r in enrolled:
                name = f"{r['first_name']} {r['last_name']}"
                grade = r["grade"] if r["grade"] else "-"
                self.tree.insert("", "end", values=(r["student_id"], name, r["school"], grade))
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def apply_grade_to_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("เลือกก่อน", "กรุณาเลือกแถวในตาราง")
            return
        g = self.grade_var.get().strip()
        if g not in GRADES:
            messagebox.showwarning("เกรดไม่ถูกต้อง", "กรุณาเลือกเกรดจากรายการ")
            return
        item = sel[0]
        vals = list(self.tree.item(item, "values"))
        vals[3] = g
        self.tree.item(item, values=vals)

    def save(self):
        try:
            grade_map = {}
            for item in self.tree.get_children():
                sid, _name, _school, grade = self.tree.item(item, "values")
                if grade in GRADES:
                    grade_map[sid] = grade
            self.controller.save_grades(self.subject_code, grade_map)
            messagebox.showinfo("Saved", "บันทึกเกรดเรียบร้อย")
            self.refresh()
        except Exception as e:
            messagebox.showerror("Error", str(e))
