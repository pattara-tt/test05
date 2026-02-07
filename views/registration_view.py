import tkinter as tk
from tkinter import ttk, messagebox

class RegistrationView(ttk.Frame):
    def __init__(self, parent, controller, student_id: str):
        super().__init__(parent, padding=16)
        self.controller = controller
        self.student_id = student_id

        header = ttk.Frame(self)
        header.pack(fill="x")
        ttk.Label(header, text="หน้าลงทะเบียนเรียน", font=("Segoe UI", 16, "bold")).pack(side="left")
        ttk.Button(header, text="Logout", command=self.controller.logout).pack(side="right")

        tools = ttk.Frame(self)
        tools.pack(fill="x", pady=(12, 8))
        ttk.Label(tools, text="เทอม:").pack(side="left")
        self.term_var = tk.IntVar(value=1)
        term_cb = ttk.Combobox(tools, width=6, state="readonly", values=[1,2], textvariable=self.term_var)
        term_cb.pack(side="left", padx=(8, 12))
        ttk.Button(tools, text="โหลดรายวิชา", command=self.refresh).pack(side="left")

        ttk.Label(self, text="รายวิชาในหลักสูตรที่ยังไม่ได้ลง และผ่านเงื่อนไข (prereq ต้องมีเกรดแล้ว)", foreground="#555").pack(anchor="w", pady=(0, 10))

        actions = ttk.Frame(self)
        actions.pack(fill="x", pady=(0, 10))
        ttk.Button(actions, text="ลงทะเบียนวิชาที่เลือก", command=self.enroll_selected).pack(side="left")
        ttk.Button(actions, text="กลับหน้าโปรไฟล์", command=self.go_back).pack(side="left", padx=(10,0))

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

        self.refresh()

    def refresh(self):
        try:
            term = int(self.term_var.get())
            subs = self.controller.get_available_subjects(self.student_id, term)
            for i in self.tree.get_children():
                self.tree.delete(i)
            for s in subs:
                pre = s["prereq_subject_code"] if s["prereq_subject_code"] else "-"
                self.tree.insert("", "end", values=(s["subject_code"], s["name"], s["credits"], s["instructor_name"], pre))
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def enroll_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("เลือกก่อน", "กรุณาเลือกรายวิชาในตาราง")
            return
        code = self.tree.item(sel[0], "values")[0]
        try:
            self.controller.enroll(self.student_id, code)
            # controller จะพากลับ profile ตาม rule
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def go_back(self):
        # กลับโปรไฟล์
        try:
            self.controller.app.show_student_profile(self.student_id)  # safe fallback (แต่ปกติไม่ใช้)
        except:
            # ใช้การ enroll flow จะกลับเองอยู่แล้ว; ถ้าไม่เข้าถึง app ก็เรียกผ่าน controller โดยตรงไม่ได้
            # แต่เพื่อความชัวร์: ให้ enroll ไม่เกี่ยว ก็ให้ logout? (ไม่ทำ)
            pass
