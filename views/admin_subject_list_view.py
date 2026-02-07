import tkinter as tk
from tkinter import ttk, messagebox

class AdminSubjectListView(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, padding=16)
        self.controller = controller

        header = ttk.Frame(self)
        header.pack(fill="x")
        ttk.Label(header, text="Admin: รายวิชาในหลักสูตร", font=("Segoe UI", 16, "bold")).pack(side="left")
        ttk.Button(header, text="Logout", command=self.controller.logout).pack(side="right")

        tools = ttk.Frame(self)
        tools.pack(fill="x", pady=(12, 8))

        ttk.Label(tools, text="หลักสูตร:").pack(side="left")
        self.curr_var = tk.StringVar()
        self.curr_cb = ttk.Combobox(tools, textvariable=self.curr_var, width=38, state="readonly")
        self.curr_cb.pack(side="left", padx=(8, 12))

        ttk.Label(tools, text="เทอม:").pack(side="left")
        self.term_var = tk.IntVar(value=1)
        term_cb = ttk.Combobox(tools, textvariable=self.term_var, width=6, state="readonly", values=[1,2])
        term_cb.pack(side="left", padx=(8, 12))

        ttk.Button(tools, text="โหลดรายวิชา", command=self.refresh).pack(side="left")

        actions = ttk.Frame(self)
        actions.pack(fill="x", pady=(8, 10))
        ttk.Button(actions, text="ไปหน้ากรอกเกรด (รายวิชาที่เลือก)", command=self.open_grade_entry).pack(side="left")

        self.tree = ttk.Treeview(self, columns=("code","name","credits","instructor","prereq"), show="headings")
        for c, txt, w in [
            ("code","Subject Code",120),
            ("name","Subject Name",360),
            ("credits","Credits",70),
            ("instructor","Instructor",160),
            ("prereq","Prereq",120),
        ]:
            self.tree.heading(c, text=txt)
            self.tree.column(c, width=w, anchor="w")
        self.tree.pack(fill="both", expand=True)

        self.curriculums = []
        self.load_curriculums()
        self.refresh()

    def load_curriculums(self):
        try:
            self.curriculums = self.controller.get_curriculums()
            items = [f"{c['curriculum_name']} ({c['curriculum_id']})" for c in self.curriculums]
            self.curr_cb["values"] = items
            if items:
                self.curr_cb.current(0)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _selected_curriculum_id(self):
        idx = self.curr_cb.current()
        if idx < 0 or idx >= len(self.curriculums):
            return None
        return self.curriculums[idx]["curriculum_id"]

    def refresh(self):
        try:
            cid = self._selected_curriculum_id()
            if not cid:
                return
            term = int(self.term_var.get())
            subs = self.controller.get_subjects_for(cid, term)
            for i in self.tree.get_children():
                self.tree.delete(i)
            for s in subs:
                pre = s["prereq_subject_code"] if s["prereq_subject_code"] else "-"
                self.tree.insert("", "end", values=(s["subject_code"], s["name"], s["credits"], s["instructor_name"], pre))
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def open_grade_entry(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("เลือกก่อน", "กรุณาเลือกรายวิชาในตาราง")
            return
        code = self.tree.item(sel[0], "values")[0]
        try:
            self.controller.open_grade_entry(code)
        except Exception as e:
            messagebox.showerror("Error", str(e))
