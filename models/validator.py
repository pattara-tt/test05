from datetime import date

class Validator:
    @staticmethod
    def validate_student_id(student_id: str):
        if len(student_id) != 8 or not student_id.isdigit() or not student_id.startswith("69"):
            raise ValueError("รหัสนักเรียนต้องเป็นเลข 8 หลัก และขึ้นต้นด้วย 69")

    @staticmethod
    def validate_subject_code(subject_code: str):
        if len(subject_code) != 8 or not subject_code.isdigit():
            raise ValueError("รหัสวิชาต้องเป็นเลข 8 หลัก")
        if not (subject_code.startswith("0550") or subject_code.startswith("9069")):
            raise ValueError("รหัสวิชาต้องขึ้นต้นด้วย 0550 (คณะ) หรือ 9069 (ศึกษาทั่วไป)")

    @staticmethod
    def validate_curriculum_id(curriculum_id: str):
        if len(curriculum_id) != 8 or not curriculum_id.isdigit() or curriculum_id.startswith("0"):
            raise ValueError("รหัสหลักสูตรต้องเป็นเลข 8 หลัก และตัวแรกห้ามเป็น 0")

    @staticmethod
    def validate_credits(credits: int):
        if credits <= 0:
            raise ValueError("หน่วยกิตต้องมากกว่า 0")

    @staticmethod
    def validate_age_at_least_15(dob_iso: str):
        # dob_iso: YYYY-MM-DD
        y, m, d = dob_iso.split("-")
        dob = date(int(y), int(m), int(d))
        today = date.today()

        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        if age < 15:
            raise ValueError("นักเรียนต้องมีอายุอย่างน้อย 15 ปี")
