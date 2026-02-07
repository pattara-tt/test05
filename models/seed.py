from models.db import get_conn
from models.validator import Validator
from datetime import date

def _iso_years_ago(years: int, month=1, day=1):
    today = date.today()
    y = today.year - years
    return f"{y:04d}-{month:02d}-{day:02d}"

def seed_if_needed():
    conn = get_conn()
    cur = conn.cursor()

    # ถ้ามี Users แล้วถือว่า seed แล้ว
    has_user = cur.execute("SELECT 1 FROM Users LIMIT 1").fetchone()
    if has_user:
        conn.close()
        return

    # Curriculums (2 หลักสูตร)
    c1 = {"id":"12345678", "name":"Computer Science (Year 1)", "dept":"Computing"}
    c2 = {"id":"23456789", "name":"Business (Year 1)", "dept":"Business"}

    Validator.validate_curriculum_id(c1["id"])
    Validator.validate_curriculum_id(c2["id"])

    # Subjects >= 10, มี prereq อย่างน้อย 1, ครอบคลุม 2 หลักสูตร, เทอมละ >= 3
    subjects = [
        # Curriculum 1 Term 1
        ("05500001","Intro to Programming",3,"Dr. Ada", None),
        ("05500002","Discrete Math",3,"Dr. Turing", None),
        ("90690001","English I",3,"Ms. Jane", None),
        # Curriculum 1 Term 2 (มี prereq)
        ("05500003","Data Structures",3,"Dr. Knuth","05500001"),
        ("05500004","Computer Organization",3,"Dr. Von", None),
        ("90690002","English II",3,"Ms. Jane","90690001"),
        # Curriculum 2 Term 1
        ("05500005","Business Computing",3,"Mr. Smith", None),
        ("90690003","Critical Thinking",3,"Ms. Lee", None),
        ("05500006","Intro Economics",3,"Dr. Keynes", None),
        # Curriculum 2 Term 2
        ("05500007","Accounting I",3,"Dr. Cook", None),
        ("05500008","Marketing Basics",3,"Dr. Kotler", None),
        ("90690004","Presentation Skills",3,"Ms. Lee", None),
    ]

    for code, name, credits, inst, pre in subjects:
        Validator.validate_subject_code(code)
        Validator.validate_credits(credits)
        if pre:
            Validator.validate_subject_code(pre)

    cur.executemany("""
        INSERT INTO Subjects(subject_code,name,credits,instructor_name,prereq_subject_code)
        VALUES (?,?,?,?,?)
    """, subjects)

    # SubjectStructure: ปี 1
    # Curriculum 1
    struct = []
    struct += [(c1["id"], c1["name"], c1["dept"], "05500001", 1)]
    struct += [(c1["id"], c1["name"], c1["dept"], "05500002", 1)]
    struct += [(c1["id"], c1["name"], c1["dept"], "90690001", 1)]
    struct += [(c1["id"], c1["name"], c1["dept"], "05500003", 2)]
    struct += [(c1["id"], c1["name"], c1["dept"], "05500004", 2)]
    struct += [(c1["id"], c1["name"], c1["dept"], "90690002", 2)]
    # Curriculum 2
    struct += [(c2["id"], c2["name"], c2["dept"], "05500005", 1)]
    struct += [(c2["id"], c2["name"], c2["dept"], "90690003", 1)]
    struct += [(c2["id"], c2["name"], c2["dept"], "05500006", 1)]
    struct += [(c2["id"], c2["name"], c2["dept"], "05500007", 2)]
    struct += [(c2["id"], c2["name"], c2["dept"], "05500008", 2)]
    struct += [(c2["id"], c2["name"], c2["dept"], "90690004", 2)]

    cur.executemany("""
        INSERT INTO SubjectStructure(curriculum_id,curriculum_name,department,subject_code,term)
        VALUES (?,?,?,?,?)
    """, struct)

    # Students >= 10 (อายุ >= 15), มี admin 1 คนใน Users
    students = []
    for i in range(10):
        sid = f"69{100000+i:06d}"  # 8 หลักขึ้นต้น 69
        Validator.validate_student_id(sid)
        title = "นาย" if i % 2 == 0 else "นางสาว"
        fn = f"Student{i}"
        ln = "Demo"
        dob = _iso_years_ago(16 + (i % 3), 1, 1)  # 16-18 ปี
        school = "เตรียมอุดม" if i < 5 else "สวนกุหลาบ"
        email = f"student{i}@demo.com"
        curriculum_id = c1["id"] if i < 5 else c2["id"]
        students.append((sid, title, fn, ln, dob, school, email, curriculum_id))

    cur.executemany("""
        INSERT INTO Students(student_id,title,first_name,last_name,dob,school,email,curriculum_id)
        VALUES (?,?,?,?,?,?,?,?)
    """, students)

    # Users (login)
    # Admin
    cur.execute("INSERT INTO Users(email, role, student_id) VALUES (?,?,?)", ("admin@demo.com","admin",None))
    # Students
    for sid, *_rest, email, _cid in students:
        cur.execute("INSERT INTO Users(email, role, student_id) VALUES (?,?,?)", (email,"student",sid))

    # ทำตัวอย่างเกรดบางอันเพื่อให้ prereq ผ่านได้
    # ให้ student0 ผ่าน Intro to Programming => ลง Data Structures ได้
    cur.execute("""
        INSERT INTO RegisteredSubject(student_id, subject_code, grade)
        VALUES (?,?,?)
    """, (students[0][0], "05500001", "B+"))

    conn.commit()
    conn.close()
