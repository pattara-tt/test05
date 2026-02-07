from models.services import StudentService, RegistrationService

class StudentController:
    def __init__(self, app):
        self.app = app
        self.student_service = StudentService()
        self.reg_service = RegistrationService()

    def logout(self):
        self.app.logout()

    def require_student_or_admin(self, student_id: str):
        role = self.app.session.get("role")
        if role == "admin":
            return
        if role == "student" and self.app.session.get("student_id") == student_id:
            return
        raise ValueError("คุณไม่มีสิทธิ์ดูข้อมูลนักเรียนคนอื่น")

    # Profile
    def get_profile_data(self, student_id: str):
        self.require_student_or_admin(student_id)
        return self.student_service.get_student_profile(student_id)

    def open_registration(self, student_id: str):
        self.require_student_or_admin(student_id)
        self.app.show_registration(student_id)

    # Registration
    def get_available_subjects(self, student_id: str, term: int):
        self.require_student_or_admin(student_id)
        return self.reg_service.list_available_subjects(student_id, term)

    def enroll(self, student_id: str, subject_code: str):
        self.require_student_or_admin(student_id)
        self.reg_service.enroll(student_id, subject_code)
        # rule: ลงทะเบียนสำเร็จ ต้องกลับไปหน้าประวัตินักเรียน
        self.app.show_student_profile(student_id)
