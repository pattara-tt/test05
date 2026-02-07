from models.repositories import UserRepo, StudentRepo, SubjectRepo, StructureRepo, RegistrationRepo
from models.validator import Validator

class AuthService:
    def __init__(self):
        self.users = UserRepo()
        self.students = StudentRepo()

    def login(self, email: str):
        email = (email or "").strip().lower()
        if not email or "@" not in email:
            raise ValueError("กรุณากรอกอีเมลให้ถูกต้อง")

        user = self.users.get_by_email(email)
        if not user:
            raise ValueError("ไม่พบผู้ใช้นี้ในระบบ (ลองใช้ seed: admin@demo.com หรือ student0@demo.com)")

        if user["role"] == "student":
            if not user["student_id"]:
                raise ValueError("ข้อมูลผู้ใช้ student ไม่สมบูรณ์ (ไม่มี student_id)")
            st = self.students.get_by_id(user["student_id"])
            if not st:
                raise ValueError("ไม่พบนักเรียนที่ผูกกับบัญชีนี้")
            # ตรวจอายุ >= 15 ตาม rule
            Validator.validate_age_at_least_15(st["dob"])

        return user  # {email, role, student_id}

class StudentService:
    def __init__(self):
        self.students = StudentRepo()
        self.reg = RegistrationRepo()
        self.struct = StructureRepo()

    def get_student_profile(self, student_id: str):
        st = self.students.get_by_id(student_id)
        if not st:
            raise ValueError("ไม่พบนักเรียน")
        info = self.struct.curriculum_info(st["curriculum_id"])
        regs = self.reg.list_student_registered(student_id)
        return st, info, regs

class RegistrationService:
    def __init__(self):
        self.students = StudentRepo()
        self.subjects = SubjectRepo()
        self.reg = RegistrationRepo()

    def list_available_subjects(self, student_id: str, term: int):
        st = self.students.get_by_id(student_id)
        if not st:
            raise ValueError("ไม่พบนักเรียน")

        curriculum_id = st["curriculum_id"]
        subs = self.subjects.list_by_curriculum_and_term(curriculum_id, term)

        # กรอง: ยังไม่เคยลง + ผ่าน prereq (ถ้ามี ต้องมีเกรดแล้ว)
        available = []
        for s in subs:
            if self.reg.is_already_enrolled(student_id, s["subject_code"]):
                continue
            prereq = s["prereq_subject_code"]
            if prereq:
                if not self.reg.has_completed_subject(student_id, prereq):
                    continue
            available.append(s)
        return available

    def enroll(self, student_id: str, subject_code: str):
        # enroll อย่างเดียว (prereq ถูกกรองแล้วที่ view แต่ยังกันซ้ำใน service)
        st = self.students.get_by_id(student_id)
        if not st:
            raise ValueError("ไม่พบนักเรียน")
        subj = self.subjects.get_by_code(subject_code)
        if not subj:
            raise ValueError("ไม่พบรายวิชา")

        prereq = subj["prereq_subject_code"]
        if prereq and (not self.reg.has_completed_subject(student_id, prereq)):
            raise ValueError("ยังไม่ผ่านวิชาบังคับก่อน จึงลงทะเบียนไม่ได้")

        if self.reg.is_already_enrolled(student_id, subject_code):
            raise ValueError("ลงทะเบียนวิชานี้ไปแล้ว")

        self.reg.enroll(student_id, subject_code)

class AdminService:
    def __init__(self):
        self.students = StudentRepo()
        self.subjects = SubjectRepo()
        self.reg = RegistrationRepo()

    def list_students(self, search="", school="", sort_by="name"):
        return self.students.list_students(search, school, sort_by)

    def list_schools(self):
        return self.students.list_schools()

    def list_curriculums(self):
        return self.subjects.list_curriculums()

    def list_subjects(self, curriculum_id: str, term: int):
        return self.subjects.list_by_curriculum_and_term(curriculum_id, term)

class GradeService:
    VALID_GRADES = ["A","B+","B","C+","C","D+","D","F"]

    def __init__(self):
        self.reg = RegistrationRepo()
        self.subjects = SubjectRepo()

    def get_grade_entry_data(self, subject_code: str):
        subj = self.subjects.get_by_code(subject_code)
        if not subj:
            raise ValueError("ไม่พบรายวิชา")
        enrolled = self.reg.list_enrolled_students_for_subject(subject_code)
        count = self.reg.count_enrolled(subject_code)
        # rule: จำนวนคนลงทะเบียน ≥ 0 (count จาก DB ไม่มีติดลบอยู่แล้ว)
        return subj, enrolled, count

    def save_grades(self, subject_code: str, grade_map: dict):
        # grade_map: {student_id: grade}
        for sid, g in grade_map.items():
            if g not in self.VALID_GRADES:
                continue
            self.reg.update_grade(sid, subject_code, g)
