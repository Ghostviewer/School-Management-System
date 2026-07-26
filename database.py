"""
database.py - SQLite Database Setup and Connection for School Management System
"""

import sqlite3
import os
from datetime import date, datetime


class Database:
    _instance = None

    def __new__(cls, db_path=None):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.db_path = db_path or os.path.join(os.path.dirname(__file__), "school.db")
            cls._instance.conn = None
        return cls._instance

    def connect(self):
        """Create and return a database connection."""
        if self.conn is None:
            self.conn = sqlite3.connect(self.db_path)
            self.conn.execute("PRAGMA foreign_keys = ON")
            self.conn.row_factory = sqlite3.Row
        return self.conn

    def get_cursor(self):
        """Get a cursor from the connection."""
        conn = self.connect()
        return conn.cursor()

    def close(self):
        """Close the database connection."""
        if self.conn:
            self.conn.close()
            self.conn = None

    def commit(self):
        """Commit the current transaction."""
        if self.conn:
            self.conn.commit()

    def init_tables(self):
        """Create all tables if they don't exist."""
        cursor = self.get_cursor()

        # Classes table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS classes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE
            )
        """)

        # Subjects table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS subjects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE
            )
        """)

        # Students table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                admission_no TEXT NOT NULL UNIQUE,
                class_id INTEGER NOT NULL,
                contact TEXT,
                FOREIGN KEY (class_id) REFERENCES classes(id) ON DELETE CASCADE
            )
        """)

        # Teachers table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS teachers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                subject_id INTEGER NOT NULL,
                contact TEXT,
                FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE CASCADE
            )
        """)

        # Exams table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS exams (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                date TEXT NOT NULL
            )
        """)

        # Results table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                subject_id INTEGER NOT NULL,
                grade TEXT NOT NULL,
                exam_id INTEGER NOT NULL,
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
                FOREIGN KEY (subject_id) REFERENCES subjects(id) ON DELETE CASCADE,
                FOREIGN KEY (exam_id) REFERENCES exams(id) ON DELETE CASCADE
            )
        """)

        # Attendance table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                date TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('Present', 'Absent')),
                FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
                UNIQUE(student_id, date)
            )
        """)

        # Users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('admin', 'teacher', 'student')),
                student_id	INTEGER,
                teacher_id	INTEGER,
                FOREIGN KEY(student_id) REFERENCES students(id),
                FOREIGN KEY(teacher_id) REFERENCES teachers(id)
                        )
        """)

        self.commit()

    def seed_data(self):
        """Insert sample data if tables are empty."""
        cursor = self.get_cursor()

        # Check if data already exists
        cursor.execute("SELECT COUNT(*) FROM classes")
        if cursor.fetchone()[0] > 0:
            return  # Already seeded

        # Classes
        classes = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12"]
        for cls in classes:
            cursor.execute("INSERT INTO classes (name) VALUES (?)", (cls,))

        # Subjects
        subjects = ["Mathematics", "English", "Physics", "Chemistry", "Biology",
                     "History", "Geography", "Computer Science", "Bangla", "Arabic"]
        for subj in subjects:
            cursor.execute("INSERT INTO subjects (name) VALUES (?)", (subj,))

        # Students
        students_data = [
            ("Jessica Rose", "STU001", 10, "0123456789"),
            ("John Doe", "STU002", 10, "0123456790"),
            ("Alice Johnson", "STU003", 10, "0123456791"),
            ("Bob Smith", "STU004", 9, "0123456792"),
            ("Charlie Brown", "STU005", 9, "0123456793"),
        ]
        for name, adm_no, class_id, contact in students_data:
            cursor.execute(
                "INSERT INTO students (name, admission_no, class_id, contact) VALUES (?, ?, ?, ?)",
                (name, adm_no, class_id, contact)
            )

        # Teachers
        teachers_data = [
            ("Ms. Smith", 1, "0123456800"),
            ("Mr. Johnson", 3, "0123456801"),
            ("Mrs. Williams", 4, "0123456802"),
            ("Dr. Brown", 5, "0123456803"),
        ]
        for name, subj_id, contact in teachers_data:
            cursor.execute(
                "INSERT INTO teachers (name, subject_id, contact) VALUES (?, ?, ?)",
                (name, subj_id, contact)
            )

        # Exams
        exams_data = [
            ("Class Test 1", "2024-01-15"),
            ("Class Test 2", "2024-02-20"),
            ("First Semester", "2024-04-10"),
            ("Final Exam", "2024-06-25"),
        ]
        for name, date_str in exams_data:
            cursor.execute("INSERT INTO exams (name, date) VALUES (?, ?)", (name, date_str))

        # Results
        results_data = [
            (1, 1, "A+", 1), (1, 3, "A", 1), (1, 4, "A+", 1), (1, 5, "A+", 1),
            (2, 1, "B+", 1), (2, 3, "A", 1), (2, 4, "B", 1),
            (1, 1, "A+", 2), (1, 3, "A+", 2), (1, 4, "A+", 2),
            (2, 1, "A", 2), (2, 3, "A", 2),
        ]
        for student_id, subject_id, grade, exam_id in results_data:
            cursor.execute(
                "INSERT INTO results (student_id, subject_id, grade, exam_id) VALUES (?, ?, ?, ?)",
                (student_id, subject_id, grade, exam_id)
            )

        # Attendance (includes today for today's stats to work)
        from datetime import date, timedelta
        today = date.today().isoformat()
        yesterday = (date.today() - timedelta(days=1)).isoformat()
        attendance_data = [
            (1, "2024-01-10", "Present"), (1, "2024-01-11", "Present"), (1, "2024-01-12", "Present"),
            (2, "2024-01-10", "Present"), (2, "2024-01-11", "Absent"), (2, "2024-01-12", "Present"),
            (3, "2024-01-10", "Present"), (3, "2024-01-11", "Present"), (3, "2024-01-12", "Absent"),
            (4, "2024-01-10", "Absent"), (4, "2024-01-11", "Present"), (4, "2024-01-12", "Present"),
            (5, "2024-01-10", "Present"), (5, "2024-01-11", "Present"), (5, "2024-01-12", "Present"),
            # Today's attendance
            (1, today, "Present"), (2, today, "Present"), (3, today, "Absent"),
            (4, today, "Present"), (5, today, "Present"),
            # Yesterday
            (1, yesterday, "Present"), (2, yesterday, "Absent"),
            (3, yesterday, "Present"), (4, yesterday, "Present"), (5, yesterday, "Present"),
        ]
        for student_id, date_str, status in attendance_data:
            cursor.execute(
                "INSERT INTO attendance (student_id, date, status) VALUES (?, ?, ?)",
                (student_id, date_str, status)
            )

       # Users
        users = [
    ("admin", "admin123", "admin", None, None),

    ("jessica", "student123", "student", 1, None),
    ("john", "student123", "student", 2, None),
    ("alice", "student123", "student", 3, None),
    ("bob", "student123", "student", 4, None),
    ("charlie", "student123", "student", 5, None),

    ("smith", "teacher123", "teacher", None, 1),
    ("johnson", "teacher123", "teacher", None, 2),
    ("williams", "teacher123", "teacher", None, 3),
    ("brown", "teacher123", "teacher", None, 4),]

        cursor.executemany("""
            INSERT INTO users(username,password,role,student_id,teacher_id)
            VALUES(?,?,?,?,?)
            """, users)

        self.commit()

