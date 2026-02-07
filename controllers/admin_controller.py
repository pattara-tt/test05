from models.services import AdminService, StudentService, GradeService

class AdminController:
    def __init__(self, app):
        self.app = app
        self.admin_service = AdminService()
        self.student_service = StudentService()
        self.grade_service = GradeService()

    def require_admin(self):
        if self.app.session.get("role") != "admin":
            raise ValueError("เฉพาะแอดมินเท่านั้น")

    def logout(self):
        self.app.logout()

    # Student List
    def get_student_list_data(self, search="", school="", sort_by="name"):
        self.require_admin()
        students = self.admin_service.list_students(search, school, sort_by)
        schools = self.admin_service.list_schools()
        return students, schools

    def open_student_profile(self, student_id: str):
        self.require_admin()
        self.app.show_student_profile(student_id)

    # Subjects
    def open_subject_list(self):
        self.require_admin()
        self.app.show_admin_subject_list()

    def get_curriculums(self):
        self.require_admin()
        return self.admin_service.list_curriculums()

    def get_subjects_for(self, curriculum_id: str, term: int):
        self.require_admin()
        return self.admin_service.list_subjects(curriculum_id, term)

    def open_grade_entry(self, subject_code: str):
        self.require_admin()
        self.app.show_grade_entry(subject_code)

    # Grade Entry
    def get_grade_entry_data(self, subject_code: str):
        self.require_admin()
        return self.grade_service.get_grade_entry_data(subject_code)

    def save_grades(self, subject_code: str, grade_map: dict):
        self.require_admin()
        self.grade_service.save_grades(subject_code, grade_map)
