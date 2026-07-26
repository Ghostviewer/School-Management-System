"""
models.py - Data access layer for School Management System
"""

from database import Database



class StudentModel:
    def __init__(self):
        self.db = Database()

    def get_all(self):
        cursor = self.db.get_cursor()
        cursor.execute("""
            SELECT s.id, s.name, s.admission_no, c.name AS class_name, s.contact
            FROM students s
            JOIN classes c ON s.class_id = c.id
            ORDER BY s.id
        """)
        return cursor.fetchall()

    def get_by_id(self, student_id):
        cursor = self.db.get_cursor()
        cursor.execute("SELECT * FROM students WHERE id = ?", (student_id,))
        return cursor.fetchone()

    def add(self, name, admission_no, class_id, contact):
        cursor = self.db.get_cursor()
        cursor.execute(
            "INSERT INTO students (name, admission_no, class_id, contact) VALUES (?, ?, ?, ?)",
            (name, admission_no, class_id, contact)
        )
        self.db.commit()
        return cursor.lastrowid

    def update(self, student_id, name, admission_no, class_id, contact):
        cursor = self.db.get_cursor()
        cursor.execute(
            "UPDATE students SET name=?, admission_no=?, class_id=?, contact=? WHERE id=?",
            (name, admission_no, class_id, contact, student_id)
        )
        self.db.commit()

    def delete(self, student_id):
        cursor = self.db.get_cursor()
        cursor.execute("DELETE FROM students WHERE id = ?", (student_id,))
        self.db.commit()


class TeacherModel:
    def __init__(self):
        self.db = Database()

    def get_all(self):
        cursor = self.db.get_cursor()
        cursor.execute("""
            SELECT t.id, t.name, sub.name AS subject_name, t.contact
            FROM teachers t
            JOIN subjects sub ON t.subject_id = sub.id
            ORDER BY t.id
        """)
        return cursor.fetchall()

    def add(self, name, subject_id, contact):
        cursor = self.db.get_cursor()
        cursor.execute(
            "INSERT INTO teachers (name, subject_id, contact) VALUES (?, ?, ?)",
            (name, subject_id, contact)
        )
        self.db.commit()
        return cursor.lastrowid

    def update(self, teacher_id, name, subject_id, contact):
        cursor = self.db.get_cursor()
        cursor.execute(
            "UPDATE teachers SET name=?, subject_id=?, contact=? WHERE id=?",
            (name, subject_id, contact, teacher_id)
        )
        self.db.commit()

    def delete(self, teacher_id):
        cursor = self.db.get_cursor()
        cursor.execute("DELETE FROM teachers WHERE id = ?", (teacher_id,))
        self.db.commit()


class ClassModel:
    def __init__(self):
        self.db = Database()

    def get_all(self):
        cursor = self.db.get_cursor()
        cursor.execute("SELECT id, name FROM classes ORDER BY id")
        return cursor.fetchall()

    def get_by_id(self, class_id):
        cursor = self.db.get_cursor()
        cursor.execute("SELECT * FROM classes WHERE id = ?", (class_id,))
        return cursor.fetchone()

    def add(self, name):
        cursor = self.db.get_cursor()
        cursor.execute("INSERT INTO classes (name) VALUES (?)", (name,))
        self.db.commit()
        return cursor.lastrowid

    def update(self, class_id, name):
        cursor = self.db.get_cursor()
        cursor.execute("UPDATE classes SET name=? WHERE id=?", (name, class_id))
        self.db.commit()

    def delete(self, class_id):
        cursor = self.db.get_cursor()
        cursor.execute("DELETE FROM classes WHERE id = ?", (class_id,))
        self.db.commit()


class SubjectModel:
    def __init__(self):
        self.db = Database()

    def get_all(self):
        cursor = self.db.get_cursor()
        cursor.execute("SELECT id, name FROM subjects ORDER BY id")
        return cursor.fetchall()

    def get_by_id(self, subject_id):
        cursor = self.db.get_cursor()
        cursor.execute("SELECT * FROM subjects WHERE id = ?", (subject_id,))
        return cursor.fetchone()

    def add(self, name):
        cursor = self.db.get_cursor()
        cursor.execute("INSERT INTO subjects (name) VALUES (?)", (name,))
        self.db.commit()
        return cursor.lastrowid

    def update(self, subject_id, name):
        cursor = self.db.get_cursor()
        cursor.execute("UPDATE subjects SET name=? WHERE id=?", (name, subject_id))
        self.db.commit()

    def delete(self, subject_id):
        cursor = self.db.get_cursor()
        cursor.execute("DELETE FROM subjects WHERE id = ?", (subject_id,))
        self.db.commit()


class ExamModel:
    def __init__(self):
        self.db = Database()

    def get_all(self):
        cursor = self.db.get_cursor()
        cursor.execute("SELECT id, name, date FROM exams ORDER BY id")
        return cursor.fetchall()

    def get_by_id(self, exam_id):
        cursor = self.db.get_cursor()
        cursor.execute("SELECT * FROM exams WHERE id = ?", (exam_id,))
        return cursor.fetchone()

    def add(self, name, date_str):
        cursor = self.db.get_cursor()
        cursor.execute("INSERT INTO exams (name, date) VALUES (?, ?)", (name, date_str))
        self.db.commit()
        return cursor.lastrowid

    def update(self, exam_id, name, date_str):
        cursor = self.db.get_cursor()
        cursor.execute("UPDATE exams SET name=?, date=? WHERE id=?", (name, date_str, exam_id))
        self.db.commit()

    def delete(self, exam_id):
        cursor = self.db.get_cursor()
        cursor.execute("DELETE FROM exams WHERE id = ?", (exam_id,))
        self.db.commit()


class ResultModel:
    def __init__(self):
        self.db = Database()

    def get_all(self):
        cursor = self.db.get_cursor()
        cursor.execute("""
            SELECT e.name AS exam_name, s.admission_no AS student_id,
                   c.name AS class_name, sub.name AS subject_name,
                   r.grade, e.date
            FROM results r
            JOIN students s ON r.student_id = s.id
            JOIN classes c ON s.class_id = c.id
            JOIN subjects sub ON r.subject_id = sub.id
            JOIN exams e ON r.exam_id = e.id
            ORDER BY r.id
        """)
        return cursor.fetchall()

    def add(self, student_id, subject_id, grade, exam_id):
        cursor = self.db.get_cursor()
        cursor.execute(
            "INSERT INTO results (student_id, subject_id, grade, exam_id) VALUES (?, ?, ?, ?)",
            (student_id, subject_id, grade, exam_id)
        )
        self.db.commit()
        return cursor.lastrowid

    def delete(self, result_id):
        cursor = self.db.get_cursor()
        cursor.execute("DELETE FROM results WHERE id = ?", (result_id,))
        self.db.commit()


class AttendanceModel:
    def __init__(self):
        self.db = Database()

    def get_all(self):
        cursor = self.db.get_cursor()
        cursor.execute("""
            SELECT s.name AS student_name, a.date, a.status
            FROM attendance a
            JOIN students s ON a.student_id = s.id
            ORDER BY a.date DESC, s.name
        """)
        return cursor.fetchall()

    def get_by_date(self, date_str):
        cursor = self.db.get_cursor()
        cursor.execute("""
            SELECT a.id, s.name, s.admission_no, a.status
            FROM attendance a
            JOIN students s ON a.student_id = s.id
            WHERE a.date = ?
            ORDER BY s.name
        """, (date_str,))
        return cursor.fetchall()

    def mark(self, student_id, date_str, status):
        cursor = self.db.get_cursor()
        cursor.execute("""
            INSERT INTO attendance (student_id, date, status)
            VALUES (?, ?, ?)
            ON CONFLICT(student_id, date) DO UPDATE SET status = excluded.status
        """, (student_id, date_str, status))
        self.db.commit()

    def get_summary(self, student_id=None):
        cursor = self.db.get_cursor()
        if student_id:
            cursor.execute("""
                SELECT status, COUNT(*) as count
                FROM attendance
                WHERE student_id = ?
                GROUP BY status
            """, (student_id,))
        else:
            cursor.execute("""
                SELECT status, COUNT(*) as count
                FROM attendance
                GROUP BY status
            """)
        return cursor.fetchall()


class UserModel:
    def __init__(self):
        self.db = Database()

    def authenticate(self, username, password):
        cursor = self.db.get_cursor()

        cursor.execute("""
            SELECT id, username, role
            FROM users
            WHERE username=? AND password=?
        """, (username, password))

        row = cursor.fetchone()

        if row:
            user = dict(row)
            # Look up student_id if role is student
            if user["role"] == "student":
                cursor.execute("SELECT id FROM students WHERE LOWER(name) LIKE LOWER(?)", (f"{username}%",))
                student_row = cursor.fetchone()
                user["student_id"] = student_row["id"] if student_row else None
                user["teacher_id"] = None
            elif user["role"] == "teacher":
                cursor.execute("SELECT id FROM teachers WHERE LOWER(name) LIKE LOWER(?)", (f"%{username}%",))
                teacher_row = cursor.fetchone()
                user["teacher_id"] = teacher_row["id"] if teacher_row else None
                user["student_id"] = None
            else:
                user["student_id"] = None
                user["teacher_id"] = None
            return user

        return None


    def get_all(self):
        cursor = self.db.get_cursor()
        cursor.execute("SELECT id, username, role FROM users ORDER BY id")
        return cursor.fetchall()
    
    def add_user(self,username,password,role):
        cursor =self.db.get_cursor()
        cursor.execute("""insert into users(username, password, role)values(?,?,?)""",(username,password,role))
        self.db.commit()

    def delete_user(self,user_id):
        cursor=self.db.get_cursor()
        cursor.execute("delete from users where id=?",user_id)
        self.db.commit()

    def update_user(self,user_id,username,password,role):
        cursor=self.db.get_cursor()
        cursor.execute("""update users set username=?,password=?,role=? where id=?""",(username,password,role,user_id))
        self.db.commit()  

