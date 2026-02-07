import sqlite3
from pathlib import Path

DB_PATH = Path("app.db")

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn
#สร้าง 4 ตารางหลัก เเละ ตาราง user
def init_db():
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS Users (
        email TEXT PRIMARY KEY,
        role TEXT NOT NULL CHECK(role IN ('admin','student')),
        student_id TEXT NULL
    );
    """)

    # Students
    cur.execute("""
    CREATE TABLE IF NOT EXISTS Students (
        student_id TEXT PRIMARY KEY,
        title TEXT NOT NULL,
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        dob TEXT NOT NULL, -- ISO: YYYY-MM-DD
        school TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        curriculum_id TEXT NOT NULL
    );
    """)

    # Subjects
    cur.execute("""
    CREATE TABLE IF NOT EXISTS Subjects (
        subject_code TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        credits INTEGER NOT NULL CHECK(credits > 0),
        instructor_name TEXT NOT NULL,
        prereq_subject_code TEXT NULL,
        FOREIGN KEY(prereq_subject_code) REFERENCES Subjects(subject_code)
    );
    """)

    # SubjectStructure (ปี 1)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS SubjectStructure (
        curriculum_id TEXT NOT NULL,
        curriculum_name TEXT NOT NULL,
        department TEXT NOT NULL,
        subject_code TEXT NOT NULL,
        term INTEGER NOT NULL CHECK(term IN (1,2)),
        PRIMARY KEY (curriculum_id, subject_code, term),
        FOREIGN KEY(subject_code) REFERENCES Subjects(subject_code)
    );
    """)

    # RegisteredSubject (ปรับให้ใช้งานจริง: ผูก student + subject + grade)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS RegisteredSubject (
        reg_id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_id TEXT NOT NULL,
        subject_code TEXT NOT NULL,
        grade TEXT NULL CHECK(grade IN ('A','B+','B','C+','C','D+','D','F') OR grade IS NULL),
        UNIQUE(student_id, subject_code),
        FOREIGN KEY(student_id) REFERENCES Students(student_id) ON DELETE CASCADE,
        FOREIGN KEY(subject_code) REFERENCES Subjects(subject_code) ON DELETE CASCADE
    );
    """)

    conn.commit()
    conn.close()
