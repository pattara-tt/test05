from models.db import init_db
from models.seed import seed_if_needed

from views.app_window import AppWindow
from controllers.auth_controller import AuthController
from controllers.admin_controller import AdminController
from controllers.student_controller import StudentController

class AppController:
    def __init__(self):
        init_db()
        seed_if_needed()

        self.session = {"email": None, "role": None, "student_id": None}

        self.window = AppWindow(title="Pre-Registration (MVC) - Tkinter + sqlite3")
        self.auth = AuthController(self)
        self.admin = AdminController(self)
        self.student = StudentController(self)

    def start(self):
        self.show_login()
        self.window.mainloop()

    def set_session(self, email: str, role: str, student_id: str | None):
        self.session = {"email": email, "role": role, "student_id": student_id}

    def logout(self):
        self.set_session(None, None, None)
        self.show_login()

    # Navigation
    def show_login(self):
        self.window.show_login(self.auth)

    def show_admin_student_list(self):
        self.window.show_admin_student_list(self.admin)

    def show_admin_subject_list(self):
        self.window.show_admin_subject_list(self.admin)

    def show_grade_entry(self, subject_code: str):
        self.window.show_grade_entry(self.admin, subject_code)

    def show_student_profile(self, student_id: str):
        self.window.show_student_profile(self.student, student_id)

    def show_registration(self, student_id: str):
        self.window.show_registration(self.student, student_id)
