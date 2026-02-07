import tkinter as tk
from tkinter import ttk

from views.login_view import LoginView
from views.admin_student_list_view import AdminStudentListView
from views.student_profile_view import StudentProfileView
from views.registration_view import RegistrationView
from views.admin_subject_list_view import AdminSubjectListView
from views.grade_entry_view import GradeEntryView

class AppWindow(tk.Tk):
    def __init__(self, title="App"):
        super().__init__()
        self.title(title)
        self.geometry("980x620")
        self.minsize(900, 560)

        self.container = ttk.Frame(self)
        self.container.pack(fill="both", expand=True)

        self.current = None

    def _show(self, frame):
        if self.current is not None:
            self.current.destroy()
        self.current = frame
        self.current.pack(fill="both", expand=True)

    def show_login(self, auth_controller):
        self._show(LoginView(self.container, auth_controller))

    def show_admin_student_list(self, admin_controller):
        self._show(AdminStudentListView(self.container, admin_controller))

    def show_student_profile(self, student_controller, student_id: str):
        self._show(StudentProfileView(self.container, student_controller, student_id))

    def show_registration(self, student_controller, student_id: str):
        self._show(RegistrationView(self.container, student_controller, student_id))

    def show_admin_subject_list(self, admin_controller):
        self._show(AdminSubjectListView(self.container, admin_controller))

    def show_grade_entry(self, admin_controller, subject_code: str):
        self._show(GradeEntryView(self.container, admin_controller, subject_code))
