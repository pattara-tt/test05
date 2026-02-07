from models.db import get_conn
#ตรวจสอบเมลกับข้อมูลในตาราง user
class UserRepo:
    def get_by_email(self, email: str):
        conn = get_conn()
        row = conn.execute("SELECT email, role, student_id FROM Users WHERE email = ?", (email,)).fetchone()
        conn.close()
        return dict(row) if row else None

class StudentRepo:
    def list_students(self, search: str = "", school: str = "", sort_by: str = "name"):
        # sort_by: name
        # ถ้าชื่อเหมือนกัน sort by: โรงเรียน
        conn = get_conn()
        params = []
        where = "WHERE 1=1"
        if search:
            where += " AND (first_name LIKE ? OR last_name LIKE ?)"
            like = f"%{search}%"
            params.extend([like, like])
        if school:
            where += " AND school = ?"
            params.append(school)

        # age sort: จากมากไปน้อย
        order = "ORDER BY first_name, last_name"
        if sort_by == "age":
            order = "ORDER BY dob ASC, first_name, last_name"

        rows = conn.execute(f"""
            SELECT student_id, title, first_name, last_name, dob, school, email, curriculum_id
            FROM Students
            {where}
            {order}
        """, params).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def get_by_id(self, student_id: str):
        conn = get_conn()
        row = conn.execute("""
            SELECT student_id, title, first_name, last_name, dob, school, email, curriculum_id
            FROM Students WHERE student_id = ?
        """, (student_id,)).fetchone()
        conn.close()
        return dict(row) if row else None

    def list_schools(self):
        conn = get_conn()
        rows = conn.execute("SELECT DISTINCT school FROM Students ORDER BY school").fetchall()
        conn.close()
        return [r["school"] for r in rows]

class SubjectRepo:
    def get_by_code(self, subject_code: str):
        conn = get_conn()
        row = conn.execute("""
            SELECT subject_code, name, credits, instructor_name, prereq_subject_code
            FROM Subjects WHERE subject_code = ?
        """, (subject_code,)).fetchone()
        conn.close()
        return dict(row) if row else None

    def list_by_curriculum_and_term(self, curriculum_id: str, term: int):
        conn = get_conn()
        rows = conn.execute("""
            SELECT s.subject_code, s.name, s.credits, s.instructor_name, s.prereq_subject_code
            FROM SubjectStructure ss
            JOIN Subjects s ON s.subject_code = ss.subject_code
            WHERE ss.curriculum_id = ? AND ss.term = ?
            ORDER BY s.subject_code
        """, (curriculum_id, term)).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def list_curriculums(self):
        conn = get_conn()
        rows = conn.execute("""
            SELECT DISTINCT curriculum_id, curriculum_name, department
            FROM SubjectStructure
            ORDER BY curriculum_id
        """).fetchall()
        conn.close()
        return [dict(r) for r in rows]

class StructureRepo:
    def curriculum_info(self, curriculum_id: str):
        conn = get_conn()
        row = conn.execute("""
            SELECT DISTINCT curriculum_id, curriculum_name, department
            FROM SubjectStructure
            WHERE curriculum_id = ?
        """, (curriculum_id,)).fetchone()
        conn.close()
        return dict(row) if row else None

class RegistrationRepo:
    def enroll(self, student_id: str, subject_code: str):
        conn = get_conn()
        conn.execute("""
            INSERT OR IGNORE INTO RegisteredSubject(student_id, subject_code, grade)
            VALUES (?, ?, NULL)
        """, (student_id, subject_code))
        conn.commit()
        conn.close()

    def list_student_registered(self, student_id: str):
        conn = get_conn()
        rows = conn.execute("""
            SELECT rs.subject_code, rs.grade, s.name
            FROM RegisteredSubject rs
            JOIN Subjects s ON s.subject_code = rs.subject_code
            WHERE rs.student_id = ?
            ORDER BY rs.subject_code
        """, (student_id,)).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def has_completed_subject(self, student_id: str, subject_code: str):
        # completed = มี record และ grade ไม่เป็น NULL
        conn = get_conn()
        row = conn.execute("""
            SELECT 1 FROM RegisteredSubject
            WHERE student_id = ? AND subject_code = ? AND grade IS NOT NULL
        """, (student_id, subject_code)).fetchone()
        conn.close()
        return row is not None

    def is_already_enrolled(self, student_id: str, subject_code: str):
        conn = get_conn()
        row = conn.execute("""
            SELECT 1 FROM RegisteredSubject
            WHERE student_id = ? AND subject_code = ?
        """, (student_id, subject_code)).fetchone()
        conn.close()
        return row is not None

    def list_enrolled_students_for_subject(self, subject_code: str):
        conn = get_conn()
        rows = conn.execute("""
            SELECT st.student_id, st.first_name, st.last_name, st.school, rs.grade
            FROM RegisteredSubject rs
            JOIN Students st ON st.student_id = rs.student_id
            WHERE rs.subject_code = ?
            ORDER BY st.first_name, st.last_name
        """, (subject_code,)).fetchall()
        conn.close()
        return [dict(r) for r in rows]

    def count_enrolled(self, subject_code: str):
        conn = get_conn()
        row = conn.execute("""
            SELECT COUNT(*) AS c FROM RegisteredSubject WHERE subject_code = ?
        """, (subject_code,)).fetchone()
        conn.close()
        return int(row["c"])

    def update_grade(self, student_id: str, subject_code: str, grade: str):
        conn = get_conn()
        conn.execute("""
            UPDATE RegisteredSubject
            SET grade = ?
            WHERE student_id = ? AND subject_code = ?
        """, (grade, student_id, subject_code))
        conn.commit()
        conn.close()
        # ปิด sqlite3 connection
