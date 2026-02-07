from dataclasses import dataclass

@dataclass(frozen=True)
class Student:
    student_id: str
    title: str
    first_name: str
    last_name: str
    dob: str
    school: str
    email: str
    curriculum_id: str

@dataclass(frozen=True)
class Subject:
    subject_code: str
    name: str
    credits: int
    instructor_name: str
    prereq_subject_code: str | None

@dataclass(frozen=True)
class CurriculumInfo:
    curriculum_id: str
    curriculum_name: str
    department: str

@dataclass(frozen=True)
class RegistrationRow:
    subject_code: str
    grade: str | None
