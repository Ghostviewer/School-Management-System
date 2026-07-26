"""
app.py - School Management System
Complete PyQt6 application with SQLite backend
"""

import sys
import os
from datetime import date

# Add parent dir to path so imports work
sys.path.insert(0, os.path.dirname(__file__))

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QWidget, QFrame, QLineEdit, QComboBox,
    QStackedWidget, QMessageBox, QHeaderView, QDateEdit, QFormLayout, QGroupBox,
    QSplitter, QGridLayout
)
from PyQt6.QtGui import QPixmap, QFont, QIcon
from PyQt6.QtCore import Qt, QDate

from database import Database
from models import (
    StudentModel, TeacherModel, ClassModel, SubjectModel,
    ExamModel, ResultModel, AttendanceModel, UserModel
)


def init_database():
    db = Database()
    db.connect()
    db.init_tables()
    db.seed_data()

# ──────────────────────────────────────────────────────────
# LOGIN WINDOW
# ──────────────────────────────────────────────────────────
class LoginWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("School Management System ")
        self.setGeometry(100, 100, 900, 600)
        self.setStyleSheet("background-color: #f0f2f5;")
       
        # Center widget
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Login card
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 12px;
                padding: 20px;
                max-width: 450px;
            }
        """)
        card.setMaximumWidth(420)
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(15)

        # Title
        title = QLabel("School Management System")
        title.setStyleSheet("font-size: 26px; font-weight: bold; color: #000000;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(title)

        subtitle = QLabel("Please login to continue")
        subtitle.setStyleSheet("font-size: 14px; color: #333333; margin-bottom: 20px;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        card_layout.addWidget(subtitle)

        # Username
        lbl_user = QLabel("Username")
        lbl_user.setStyleSheet("font-size: 14px; font-weight: 500; color: #000000;")
        self.txt_user = QLineEdit()
        self.txt_user.setPlaceholderText("Enter username")
        self.txt_user.setStyleSheet("""
            QLineEdit {
                padding: 10px 15px;
                border: 2px solid #ccc;
                border-radius: 6px;
                font-size: 14px;
                color: #000000;
                background-color: white;
            }
            QLineEdit:focus { border-color: #2980b9; }
        """)
        card_layout.addWidget(lbl_user)
        card_layout.addWidget(self.txt_user)

        # Password
        lbl_pass = QLabel("Password")
        lbl_pass.setStyleSheet("font-size: 14px; font-weight: 500; color: #000000;")
        self.txt_pass = QLineEdit()
        self.txt_pass.setPlaceholderText("Enter password")
        self.txt_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self.txt_pass.setStyleSheet("""
            QLineEdit {
                padding: 10px 15px;
                border: 2px solid #ccc;
                border-radius: 6px;
                font-size: 14px;
                color: #000000;
                background-color: white;
            }
            QLineEdit:focus { border-color: #2980b9; }
        """)
        self.txt_pass.returnPressed.connect(self.handle_login)
        card_layout.addWidget(lbl_pass)
        card_layout.addWidget(self.txt_pass)

        # Login Button
        btn_login = QPushButton("Login")
        btn_login.setStyleSheet("""
            QPushButton {
                background-color: #2980b9;
                color: white;
                padding: 12px;
                border: none;
                border-radius: 6px;
                font-size: 16px;
                font-weight: bold;
                margin-top: 10px;
            }
            QPushButton:hover { background-color: #2471a3; }
        """)
        btn_login.clicked.connect(self.handle_login)
        card_layout.addWidget(btn_login)


        layout.addWidget(card, alignment=Qt.AlignmentFlag.AlignCenter)

    def handle_login(self):
        username = self.txt_user.text().strip()
        password = self.txt_pass.text().strip()

        if not username or not password:
            QMessageBox.warning(self, "Login Failed", "Please enter both username and password.")
            return

        user_model = UserModel()
        user = user_model.authenticate(username, password)
        if user:
            try:
                print("creating dashboard...")
                self.dashboard = DashboardWindow(user)
                print("showing dashboard...")
                self.dashboard.show()
                self.hide()
            except Exception as e:
                print("dashboard error:",e)

        else:
            QMessageBox.warning(self, "Login Failed", "Invalid username or password.")


# ──────────────────────────────────────────────────────────
# MAIN DASHBOARD WINDOW
# ──────────────────────────────────────────────────────────
class DashboardWindow(QMainWindow):
    def __init__(self, user):
        super().__init__()
       

        self.user = user
        self.username = user["username"]
        self.role = user["role"]
        self.student_id = user.get("student_id")
        self.teacher_id = user.get("teacher_id")
        print(user)
       
        self.setWindowTitle(f"School Management System - {self.role.capitalize()} Dashboard")
        self.setGeometry(100, 100, 1400, 850)
        self.setStyleSheet("background-color: #f5f6fa;")
        #initialize user
        
        # Initialize models
        self.student_model = StudentModel()
        self.teacher_model = TeacherModel()
        self.class_model = ClassModel()
        self.subject_model = SubjectModel()
        self.exam_model = ExamModel()
        self.result_model = ResultModel()
        self.attendance_model = AttendanceModel()

        # Main layout
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        sidebar = self.create_sidebar()
        main_layout.addWidget(sidebar, 1)

        # Content area with stacked widget
        self.pages = QStackedWidget()
        main_layout.addWidget(self.pages, 4)

        # Create pages based on role
        # IMPORTANT: Page indices MUST match sidebar nav_items indices below!

        if self.role == "admin":
            self.pages.addWidget(self.create_home_page())        # index 0 - HOME
            self.pages.addWidget(self.create_student_page())     # index 1
            self.pages.addWidget(self.create_teacher_page())     # index 2
            self.pages.addWidget(self.create_attendance_page())  # index 3
            self.pages.addWidget(self.create_exam_page())        # index 4
            self.pages.addWidget(self.create_class_page())       # index 5
            self.pages.addWidget(self.create_subject_page())     # index 6

        elif self.role == "teacher":
            self.pages.addWidget(self.create_home_page())         # index 0 - HOME
            self.pages.addWidget(self.create_student_page())      # index 1
            self.pages.addWidget(self.create_attendance_page())   # index 2
            self.pages.addWidget(self.create_exam_page())         # index 3
            self.pages.addWidget(self.create_class_page())        # index 4
            self.pages.addWidget(self.create_subject_page())      # index 5

        elif self.role == "student":
            self.pages.addWidget(self.create_home_page())                    # index 0 - HOME
            self.pages.addWidget(self.create_student_attendance_page())      # index 1
            self.pages.addWidget(self.create_results_page())                 # index 2

        else:
            # Unknown role - show error page
            error_page = QWidget()
            error_layout = QVBoxLayout(error_page)
            error_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            err_label = QLabel(f"❌ Unknown role: '{self.role}'. Please contact support.")
            err_label.setStyleSheet("font-size: 20px; font-weight: bold; color: red;")
            err_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            error_layout.addWidget(err_label)
            self.pages.addWidget(error_page)

        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)

        # Show first page by default
        self.pages.setCurrentIndex(0)
    def create_admin_ui(self):
        
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.addWidget(QLabel("👑 Admin Dashboard"))

        btn_students = QPushButton("Manage Students")
        btn_teachers = QPushButton("Manage Teachers")

        layout.addWidget(btn_students)
        layout.addWidget(btn_teachers)

        return widget


    def create_teacher_ui(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.addWidget(QLabel("👩‍🏫 Teacher Dashboard"))

        btn_attendance = QPushButton("Take Attendance")
        btn_results = QPushButton("Enter Results")

        layout.addWidget(btn_attendance)
        layout.addWidget(btn_results)

        return widget


    def create_student_ui(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.addWidget(QLabel("👨‍🎓 Student Dashboard"))

        btn_results = QPushButton("View Results")
        btn_attendance = QPushButton("View Attendance")

        layout.addWidget(btn_results)
        layout.addWidget(btn_attendance)

        return widget
    # ── SIDEBAR ───────────────────────────────────────────
    def create_sidebar(self):
        sidebar = QFrame()
        sidebar.setStyleSheet("""
            QFrame {
                background-color: #2c3e50;
                border: none;
            }
        """)
        sidebar.setMinimumWidth(200)
        sidebar.setMaximumWidth(220)
        sidebar_layout = QVBoxLayout()
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)

        # App title in sidebar
        title = QLabel("📚 School MS")
        title.setStyleSheet("""
            font-size: 18px;
            font-weight: bold;
            color: white;
            padding: 20px 15px;
            background-color: #1a252f;
        """)
        sidebar_layout.addWidget(title)

        # User info - role-specific
        icon_map = {"admin": "👑", "teacher": "👩‍🏫", "student": "👨‍🎓"}
        extra_map = {
            "admin": "Full Access",
            "teacher": f"ID: {self.teacher_id}",
            "student": f"ID: {self.student_id}"
        }
        user_icon = icon_map.get(self.role, "👤")
        user_extra = extra_map.get(self.role, "")
        user_info = QLabel(f"{user_icon} {self.username}\n📌 {self.role.capitalize()} | {user_extra}")
        user_info.setStyleSheet("""
            font-size: 12px;
            color: #ecf0f1;
            padding: 12px 15px;
            background-color: #34495e;
            border-bottom: 1px solid #4a6785;
        """)
        sidebar_layout.addWidget(user_info)

        # Role-based navigation items
        if self.role == "admin":
            nav_items = [
                ("🏠", "Home", 0),
                ("👨‍🎓", "Students", 1),
                ("👩‍🏫", "Teachers", 2),
                ("📋", "Attendance", 3),
                ("📝", "Exams", 4),
                ("📚", "Classes", 5),
                ("📖", "Subjects", 6),
            ]
        elif self.role == "teacher":
            nav_items = [
                ("🏠", "Home", 0),
                ("👨‍🎓", "Students", 1),
                ("📋", "Attendance", 2),
                ("📝", "Exams", 3),
                ("📚", "Classes", 4),
                ("📖", "Subjects", 5),
            ]
        else:  # student
            nav_items = [
                ("🏠", "Home", 0),
                ("📋", "My Attendance", 1),
                ("📝", "My Results", 2),
            ]

        buttton_style = """
            QPushButton {
                background-color: transparent;
                border: none;
                text-align: left;
                padding: 14px 20px;
                font-size: 15px;
                color: #ecf0f1;
                border-left: 3px solid transparent;
            }
            QPushButton:hover {
                background-color: #34495e;
                border-left: 3px solid #3498db;
                color: white;
            }
        """

        for icon, label, index in nav_items:
            btn = QPushButton(f"  {icon}  {label}")
            btn.setStyleSheet(buttton_style)
            btn.clicked.connect(lambda checked, idx=index: self.pages.setCurrentIndex(idx))
            sidebar_layout.addWidget(btn)

        # Logout button
        sidebar_layout.addStretch()
        btn_logout = QPushButton("  🚪  Logout")
        btn_logout.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                border: none;
                padding: 14px 20px;
                font-size: 15px;
                text-align: left;
            }
            QPushButton:hover { background-color: #c0392b; }
        """)
        btn_logout.clicked.connect(self.logout)
        sidebar_layout.addWidget(btn_logout)

        sidebar.setLayout(sidebar_layout)
        return sidebar

    def logout(self):
        reply = QMessageBox.question(self, "Logout", "Are you sure you want to logout?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self.login = LoginWindow()
            self.login.show()
            self.close()

    # ── HELPERS ───────────────────────────────────────────
    def _create_page_widget(self, title_text):
        """Create a standard page with scrollable content."""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)

        title = QLabel(title_text)
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #000000; padding-bottom: 15px;")
        layout.addWidget(title)

        return page, layout

    def _make_table(self, headers):
        """Create a styled table widget."""
        table = QTableWidget()
        table.setColumnCount(len(headers))
        table.setHorizontalHeaderLabels(headers)
        table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: 1px solid #ccc;
                border-radius: 8px;
                gridline-color: #ddd;
                font-size: 13px;
                color: #000000;
            }
            QTableWidget::item { padding: 8px; color: #000000; }
            QHeaderView::section {
                background-color: #2c3e50;
                color: white;
                font-weight: bold;
                font-size: 13px;
                padding: 10px;
                border: none;
            }
            QTableWidget::item:selected { background-color: #3498db; color: white; }
        """)
        table.setAlternatingRowColors(True)
        table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        table.horizontalHeader().setStretchLastSection(True)
        table.verticalHeader().setVisible(False)
        return table

    def _clear_layout(self, layout):
        """Remove all widgets from a layout."""
        while layout.count():
            item = layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def _create_placeholder_page(self, title_text, message_text):
        """Create a placeholder page for restricted sections."""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title = QLabel(title_text)
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #000000; padding-bottom: 15px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        msg = QLabel(f"🔒 {message_text}")
        msg.setStyleSheet("font-size: 16px; color: #7f8c8d; padding: 20px;")
        msg.setAlignment(Qt.AlignmentFlag.AlignCenter)
        msg.setWordWrap(True)
        layout.addWidget(msg)

        return page

    # ── PAGE 0: HOME ──────────────────────────────────────
    def create_home_page(self):
        """Role-aware home page dashboard."""
        page, layout = self._create_page_widget("🏠 Dashboard Home")

        # Role-specific welcome
        role_icons = {"admin": "👑", "teacher": "👩‍🏫", "student": "👨‍🎓"}
        icon = role_icons.get(self.role, "👤")
        welcome = QLabel(f"{icon} Welcome, {self.username}!")
        welcome.setStyleSheet("font-size: 22px; font-weight: bold; color: #2c3e50; padding-bottom: 10px;")
        layout.addWidget(welcome)

        if self.role == "admin":
            self._create_admin_home(layout)
        elif self.role == "teacher":
            self._create_teacher_home(layout)
        elif self.role == "student":
            self._create_student_home(layout)

        return page

    def _create_admin_home(self, layout):
        """Admin home: global stats + recent results."""
        cursor = Database().get_cursor()

        # Stats cards
        stats_layout = QHBoxLayout()
        cursor.execute("SELECT COUNT(*) FROM students")
        stu_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM teachers")
        teach_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM exams")
        exam_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM attendance")
        att_count = cursor.fetchone()[0]

        cards = [
            ("👨‍🎓 Students", stu_count, "#3498db"),
            ("👩‍🏫 Teachers", teach_count, "#2ecc71"),
            ("📋 Attendance Records", att_count, "#e67e22"),
            ("📝 Exams", exam_count, "#9b59b6"),
        ]
        for label, value, color in cards:
            card = QFrame()
            card.setStyleSheet(f"background-color: {color}; border-radius: 12px; padding: 20px;")
            card_layout = QVBoxLayout(card)
            card_layout.addWidget(QLabel(label), alignment=Qt.AlignmentFlag.AlignCenter)
            lbl_val = QLabel(str(value))
            lbl_val.setStyleSheet("font-size: 36px; font-weight: bold; color: white;")
            lbl_val.setAlignment(Qt.AlignmentFlag.AlignCenter)
            card_layout.addWidget(lbl_val)
            stats_layout.addWidget(card)
        layout.addLayout(stats_layout)

        # Recent results
        layout.addSpacing(20)
        results_label = QLabel("📊 Recent Exam Results")
        results_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #000000; padding-top: 10px;")
        layout.addWidget(results_label)
        table = self._make_table(["Exam Name", "Student ID", "Class", "Subject", "Grade", "Date"])
        rows = self.result_model.get_all()
        table.setRowCount(len(rows))
        for row_idx, row_data in enumerate(rows):
            for col_idx, value in enumerate(row_data):
                item = QTableWidgetItem(str(value))
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                table.setItem(row_idx, col_idx, item)
        table.resizeColumnsToContents()
        layout.addWidget(table)

    def _create_teacher_home(self, layout):
        """Teacher home: their subject + recent attendance."""
        cursor = Database().get_cursor()
        cursor.execute("""
            SELECT t.name, sub.name as subject_name
            FROM teachers t
            JOIN subjects sub ON t.subject_id = sub.id
            WHERE t.id = ?
        """, (self.teacher_id,))
        teacher = cursor.fetchone()
        if teacher:
            info = QLabel(f"📚 Your Subject: {teacher['subject_name']}")
            info.setStyleSheet("font-size: 18px; color: #2c3e50; padding: 10px 0;")
            layout.addWidget(info)

        # Stats
        stats_layout = QHBoxLayout()
        cursor.execute("SELECT COUNT(*) FROM students")
        stu_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM attendance")
        att_count = cursor.fetchone()[0]

        cards = [
            ("👨‍🎓 Total Students", stu_count, "#3498db"),
            ("📋 Attendance Records", att_count, "#27ae60"),
        ]
        for label, value, color in cards:
            card = QFrame()
            card.setStyleSheet(f"background-color: {color}; border-radius: 12px; padding: 20px;")
            card_layout = QVBoxLayout(card)
            card_layout.addWidget(QLabel(label), alignment=Qt.AlignmentFlag.AlignCenter)
            lbl_val = QLabel(str(value))
            lbl_val.setStyleSheet("font-size: 36px; font-weight: bold; color: white;")
            lbl_val.setAlignment(Qt.AlignmentFlag.AlignCenter)
            card_layout.addWidget(lbl_val)
            stats_layout.addWidget(card)
        layout.addLayout(stats_layout)

        # Recent attendance
        layout.addSpacing(15)
        att_label = QLabel("📋 Recent Attendance")
        att_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #000000;")
        layout.addWidget(att_label)
        att_table = self._make_table(["Student Name", "Date", "Status"])
        cursor.execute("""
            SELECT s.name, a.date, a.status
            FROM attendance a
            JOIN students s ON a.student_id = s.id
            ORDER BY a.date DESC
            LIMIT 20
        """)
        rows = cursor.fetchall()
        att_table.setRowCount(len(rows))
        for row_idx, row_data in enumerate(rows):
            for col_idx, value in enumerate(row_data):
                item = QTableWidgetItem(str(value))
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                if col_idx == 2:
                    if value == "Present":
                        item.setBackground(Qt.GlobalColor.green)
                        item.setForeground(Qt.GlobalColor.black)
                    else:
                        item.setBackground(Qt.GlobalColor.red)
                        item.setForeground(Qt.GlobalColor.black)
                att_table.setItem(row_idx, col_idx, item)
        att_table.resizeColumnsToContents()
        layout.addWidget(att_table)

        # Quick links
        layout.addSpacing(15)
        links = QLabel("💡 Quick Actions: Go to Students page to view students, Attendance to mark attendance")
        links.setStyleSheet("font-size: 14px; color: #7f8c8d; padding: 10px;")
        links.setWordWrap(True)
        layout.addWidget(links)

    def _create_student_home(self, layout):
        """Student home: their own stats + recent results + attendance."""
        cursor = Database().get_cursor()

        # My attendance stats
        cursor.execute("""
            SELECT status, COUNT(*) as count
            FROM attendance
            WHERE student_id = ?
            GROUP BY status
        """, (self.student_id,))
        stats = {row["status"]: row["count"] for row in cursor.fetchall()}
        total = sum(stats.values()) or 0
        present = stats.get("Present", 0)
        absent = stats.get("Absent", 0)
        att_pct = round((present / total * 100) if total > 0 else 0, 1)

        stats_layout = QHBoxLayout()
        cards = [
            ("📊 Total Days", total, "#3498db"),
            ("✅ Present", present, "#27ae60"),
            ("❌ Absent", absent, "#e74c3c"),
            ("📈 Attendance %", f"{att_pct}%", "#9b59b6"),
        ]
        for label, value, color in cards:
            card = QFrame()
            card.setStyleSheet(f"background-color: {color}; border-radius: 12px; padding: 15px;")
            card_layout = QVBoxLayout(card)
            lbl_label = QLabel(label)
            lbl_label.setStyleSheet("font-size: 13px; color: rgba(255,255,255,0.9);")
            lbl_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            card_layout.addWidget(lbl_label)
            lbl_val = QLabel(str(value))
            lbl_val.setStyleSheet("font-size: 28px; font-weight: bold; color: white;")
            lbl_val.setAlignment(Qt.AlignmentFlag.AlignCenter)
            card_layout.addWidget(lbl_val)
            stats_layout.addWidget(card)
        layout.addLayout(stats_layout)

        # My recent results
        layout.addSpacing(15)
        res_label = QLabel("📝 My Recent Results")
        res_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #000000;")
        layout.addWidget(res_label)

        table = self._make_table(["Exam Name", "Subject", "Grade", "Date"])
        cursor.execute("""
            SELECT e.name, sub.name, r.grade, e.date
            FROM results r
            JOIN subjects sub ON r.subject_id = sub.id
            JOIN exams e ON r.exam_id = e.id
            WHERE r.student_id = ?
            ORDER BY e.date DESC
            LIMIT 10
        """, (self.student_id,))
        rows = cursor.fetchall()
        table.setRowCount(len(rows))
        for row_idx, row_data in enumerate(rows):
            for col_idx, value in enumerate(row_data):
                item = QTableWidgetItem(str(value))
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                table.setItem(row_idx, col_idx, item)
        table.resizeColumnsToContents()
        layout.addWidget(table)
        if not rows:
            no_data = QLabel("No results yet. Check back after exams.")
            no_data.setStyleSheet("font-size: 14px; color: #7f8c8d; padding: 5px;")
            layout.addWidget(no_data)

        # My recent attendance
        layout.addSpacing(10)
        att_label = QLabel("📋 My Recent Attendance")
        att_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #000000;")
        layout.addWidget(att_label)

        att_table = self._make_table(["Date", "Status"])
        cursor.execute("""
            SELECT date, status
            FROM attendance
            WHERE student_id = ?
            ORDER BY date DESC
            LIMIT 10
        """, (self.student_id,))
        rows = cursor.fetchall()
        att_table.setRowCount(len(rows))
        for row_idx, row_data in enumerate(rows):
            item_date = QTableWidgetItem(row_data["date"])
            item_date.setFlags(item_date.flags() & ~Qt.ItemFlag.ItemIsEditable)
            att_table.setItem(row_idx, 0, item_date)
            item_status = QTableWidgetItem(row_data["status"])
            item_status.setFlags(item_status.flags() & ~Qt.ItemFlag.ItemIsEditable)
            if row_data["status"] == "Present":
                item_status.setBackground(Qt.GlobalColor.green)
                item_status.setForeground(Qt.GlobalColor.black)
            else:
                item_status.setBackground(Qt.GlobalColor.red)
                item_status.setForeground(Qt.GlobalColor.black)
            att_table.setItem(row_idx, 1, item_status)
        att_table.resizeColumnsToContents()
        layout.addWidget(att_table)
        if not rows:
            no_att = QLabel("No attendance records yet.")
            no_att.setStyleSheet("font-size: 14px; color: #7f8c8d; padding: 5px;")
            layout.addWidget(no_att)

    # ── PAGE 1: STUDENTS ──────────────────────────────────
    def create_student_page(self):
        page, layout = self._create_page_widget("👨‍🎓 Student Management")

        # Form
        form_group = QGroupBox("Add / Edit Student")
        form_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px; font-weight: bold; color: #000000;
                background-color: white; border-radius: 8px;
                padding: 15px; margin-top: 10px;
            }
            QGroupBox QLabel { color: #000000; font-weight: normal; }
            QGroupBox QLineEdit { color: #000000; background-color: white; border: 1px solid #ccc; padding: 6px; border-radius: 4px; }
            QGroupBox QComboBox { color: #000000; background-color: white; border: 1px solid #ccc; padding: 6px; border-radius: 4px; }
            QGroupBox QComboBox QAbstractItemView { color: #000000; background-color: white; selection-background-color: #3498db; selection-color: white; }
        """)
        form_layout = QGridLayout(form_group)

        form_layout.addWidget(QLabel("Name:"), 0, 0)
        self.stu_name = QLineEdit()
        self.stu_name.setPlaceholderText("Full name")
        form_layout.addWidget(self.stu_name, 0, 1)

        form_layout.addWidget(QLabel("Admission No:"), 0, 2)
        self.stu_adm = QLineEdit()
        self.stu_adm.setPlaceholderText("e.g. STU001")
        form_layout.addWidget(self.stu_adm, 0, 3)

        form_layout.addWidget(QLabel("Class:"), 1, 0)
        self.stu_class = QComboBox()
        self._load_classes_combo(self.stu_class)
        form_layout.addWidget(self.stu_class, 1, 1)

        form_layout.addWidget(QLabel("Contact:"), 1, 2)
        self.stu_contact = QLineEdit()
        self.stu_contact.setPlaceholderText("Phone number")
        form_layout.addWidget(self.stu_contact, 1, 3)

        # Buttons
        btn_layout = QHBoxLayout()
        btn_add = QPushButton("➕ Add Student")
        btn_add.setStyleSheet(self._btn_style("#27ae60"))
        btn_add.clicked.connect(self.add_student)

        btn_update = QPushButton("✏️ Update")
        btn_update.setStyleSheet(self._btn_style("#2980b9"))
        btn_update.clicked.connect(self.update_student)

        btn_delete = QPushButton("🗑️ Delete")
        btn_delete.setStyleSheet(self._btn_style("#e74c3c"))
        btn_delete.clicked.connect(self.delete_student)

        btn_clear = QPushButton("🔄 Clear")
        btn_clear.setStyleSheet(self._btn_style("#95a5a6"))
        btn_clear.clicked.connect(self.clear_student_form)

        btn_layout.addWidget(btn_add)
        btn_layout.addWidget(btn_update)
        btn_layout.addWidget(btn_delete)
        btn_layout.addWidget(btn_clear)
        form_layout.addLayout(btn_layout, 2, 0, 1, 4)

        layout.addWidget(form_group)

        # Table
        self.student_table = self._make_table(["ID", "Name", "Admission No", "Class", "Contact"])
        self.student_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.student_table.itemClicked.connect(self._on_student_selected)
        layout.addWidget(self.student_table)

        self._load_student_table()

        self.selected_student_id = None
        return page
        

    def _btn_style(self, color):
        return f"""
            QPushButton {{
                background-color: {color}; color: white; border: none;
                padding: 10px 18px; border-radius: 6px; font-size: 13px; font-weight: bold;
            }}
            QPushButton:hover {{ opacity: 0.8; }}
        """

    def _load_classes_combo(self, combo):
        combo.clear()
        classes = self.class_model.get_all()
        for cls in classes:
            combo.addItem(cls["name"], cls["id"])

    def _load_subjects_combo(self, combo):
        combo.clear()
        subjects = self.subject_model.get_all()
        for subj in subjects:
            combo.addItem(subj["name"], subj["id"])

    def _load_student_table(self):
        rows = self.student_model.get_all()
        self.student_table.setRowCount(len(rows))
        for row_idx, row_data in enumerate(rows):
            for col_idx, value in enumerate(row_data):
                item = QTableWidgetItem(str(value))
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.student_table.setItem(row_idx, col_idx, item)
        self.student_table.resizeColumnsToContents()

    def _on_student_selected(self, item):
        row = item.row()
        self.selected_student_id = int(self.student_table.item(row, 0).text())
        self.stu_name.setText(self.student_table.item(row, 1).text())
        self.stu_adm.setText(self.student_table.item(row, 2).text())
        # Find class in combo
        class_name = self.student_table.item(row, 3).text()
        for i in range(self.stu_class.count()):
            if self.stu_class.itemText(i) == class_name:
                self.stu_class.setCurrentIndex(i)
                break
        self.stu_contact.setText(self.student_table.item(row, 4).text())

    def add_student(self):
        name = self.stu_name.text().strip()
        adm = self.stu_adm.text().strip()
        class_id = self.stu_class.currentData()
        contact = self.stu_contact.text().strip()
        if not name or not adm:
            QMessageBox.warning(self, "Error", "Name and Admission No are required.")
            return
        try:
            self.student_model.add(name, adm, class_id, contact)
            QMessageBox.information(self, "Success", "Student added successfully!")
            self.clear_student_form()
            self._load_student_table()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to add student: {str(e)}")

    def update_student(self):
        if not self.selected_student_id:
            QMessageBox.warning(self, "Error", "Please select a student from the table first.")
            return
        name = self.stu_name.text().strip()
        adm = self.stu_adm.text().strip()
        class_id = self.stu_class.currentData()
        contact = self.stu_contact.text().strip()
        try:
            self.student_model.update(self.selected_student_id, name, adm, class_id, contact)
            QMessageBox.information(self, "Success", "Student updated successfully!")
            self.clear_student_form()
            self._load_student_table()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to update student: {str(e)}")

    def delete_student(self):
        if not self.selected_student_id:
            QMessageBox.warning(self, "Error", "Please select a student from the table first.")
            return
        reply = QMessageBox.question(self, "Confirm", "Delete this student?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self.student_model.delete(self.selected_student_id)
            QMessageBox.information(self, "Success", "Student deleted!")
            self.clear_student_form()
            self._load_student_table()

    def clear_student_form(self):
        self.stu_name.clear()
        self.stu_adm.clear()
        self.stu_contact.clear()
        if self.stu_class.count() > 0:
            self.stu_class.setCurrentIndex(0)
        self.selected_student_id = None
        


    # ── PAGE 2: TEACHERS ──────────────────────────────────
    def create_teacher_page(self):
        page, layout = self._create_page_widget("👩‍🏫 Teacher Management")

        # Form
        form_group = QGroupBox("Add / Edit Teacher")
        form_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px; font-weight: bold; color: #000000;
                background-color: white; border-radius: 8px;
                padding: 15px; margin-top: 10px;
            }
            QGroupBox QLabel { color: #000000; font-weight: normal; }
            QGroupBox QLineEdit { color: #000000; background-color: white; border: 1px solid #ccc; padding: 6px; border-radius: 4px; }
            QGroupBox QComboBox { color: #000000; background-color: white; border: 1px solid #ccc; padding: 6px; border-radius: 4px; }
            QGroupBox QComboBox QAbstractItemView { color: #000000; background-color: white; selection-background-color: #3498db; selection-color: white; }
        """)
        form_layout = QGridLayout(form_group)

        form_layout.addWidget(QLabel("Name:"), 0, 0)
        self.teacher_name = QLineEdit()
        self.teacher_name.setPlaceholderText("Full name")
        form_layout.addWidget(self.teacher_name, 0, 1)

        form_layout.addWidget(QLabel("Subject:"), 0, 2)
        self.teacher_subject = QComboBox()
        self._load_subjects_combo(self.teacher_subject)
        form_layout.addWidget(self.teacher_subject, 0, 3)

        form_layout.addWidget(QLabel("Contact:"), 1, 0)
        self.teacher_contact = QLineEdit()
        self.teacher_contact.setPlaceholderText("Phone number")
        form_layout.addWidget(self.teacher_contact, 1, 1)

        btn_layout = QHBoxLayout()
        btn_add = QPushButton("➕ Add Teacher")
        btn_add.setStyleSheet(self._btn_style("#27ae60"))
        btn_add.clicked.connect(self.add_teacher)

        btn_update = QPushButton("✏️ Update")
        btn_update.setStyleSheet(self._btn_style("#2980b9"))
        btn_update.clicked.connect(self.update_teacher)

        btn_delete = QPushButton("🗑️ Delete")
        btn_delete.setStyleSheet(self._btn_style("#e74c3c"))
        btn_delete.clicked.connect(self.delete_teacher)

        btn_clear = QPushButton("🔄 Clear")
        btn_clear.setStyleSheet(self._btn_style("#95a5a6"))
        btn_clear.clicked.connect(self.clear_teacher_form)

        btn_layout.addWidget(btn_add)
        btn_layout.addWidget(btn_update)
        btn_layout.addWidget(btn_delete)
        btn_layout.addWidget(btn_clear)
        form_layout.addLayout(btn_layout, 2, 0, 1, 4)

        layout.addWidget(form_group)

        # Table
        self.teacher_table = self._make_table(["ID", "Name", "Subject", "Contact"])
        self.teacher_table.itemClicked.connect(self._on_teacher_selected)
        layout.addWidget(self.teacher_table)

        self._load_teacher_table()
        self.selected_teacher_id = None
        return page

    def _load_teacher_table(self):
        rows = self.teacher_model.get_all()
        self.teacher_table.setRowCount(len(rows))
        for row_idx, row_data in enumerate(rows):
            for col_idx, value in enumerate(row_data):
                item = QTableWidgetItem(str(value))
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.teacher_table.setItem(row_idx, col_idx, item)
        self.teacher_table.resizeColumnsToContents()

    def _on_teacher_selected(self, item):
        row = item.row()
        self.selected_teacher_id = int(self.teacher_table.item(row, 0).text())
        self.teacher_name.setText(self.teacher_table.item(row, 1).text())
        subject_name = self.teacher_table.item(row, 2).text()
        for i in range(self.teacher_subject.count()):
            if self.teacher_subject.itemText(i) == subject_name:
                self.teacher_subject.setCurrentIndex(i)
                break
        self.teacher_contact.setText(self.teacher_table.item(row, 3).text())

    def add_teacher(self):
        name = self.teacher_name.text().strip()
        subject_id = self.teacher_subject.currentData()
        contact = self.teacher_contact.text().strip()
        if not name:
            QMessageBox.warning(self, "Error", "Name is required.")
            return
        try:
            self.teacher_model.add(name, subject_id, contact)
            QMessageBox.information(self, "Success", "Teacher added successfully!")
            self.clear_teacher_form()
            self._load_teacher_table()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to add teacher: {str(e)}")

    def update_teacher(self):
        if not self.selected_teacher_id:
            QMessageBox.warning(self, "Error", "Select a teacher from the table first.")
            return
        name = self.teacher_name.text().strip()
        subject_id = self.teacher_subject.currentData()
        contact = self.teacher_contact.text().strip()
        try:
            self.teacher_model.update(self.selected_teacher_id, name, subject_id, contact)
            QMessageBox.information(self, "Success", "Teacher updated!")
            self.clear_teacher_form()
            self._load_teacher_table()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed: {str(e)}")

    def delete_teacher(self):
        if not self.selected_teacher_id:
            QMessageBox.warning(self, "Error", "Select a teacher first.")
            return
        reply = QMessageBox.question(self, "Confirm", "Delete this teacher?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self.teacher_model.delete(self.selected_teacher_id)
            self.clear_teacher_form()
            self._load_teacher_table()

    def clear_teacher_form(self):
        self.teacher_name.clear()
        self.teacher_contact.clear()
        if self.teacher_subject.count() > 0:
            self.teacher_subject.setCurrentIndex(0)
        self.selected_teacher_id = None


    # ── PAGE: ATTENDANCE (Student view) ─────────────────
    def create_student_attendance_page(self):
        """Student-only page showing their own attendance records."""
        page, layout = self._create_page_widget("📋 My Attendance")

        # Welcome
        greet = QLabel(f"Attendance Records for {self.username}")
        greet.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50; padding-bottom: 10px;")
        layout.addWidget(greet)

        # Summary stats
        cursor = Database().get_cursor()
        cursor.execute("""
            SELECT status, COUNT(*) as count
            FROM attendance
            WHERE student_id = ?
            GROUP BY status
        """, (self.student_id,))
        stats = {row["status"]: row["count"] for row in cursor.fetchall()}

        total = sum(stats.values()) or 0
        present = stats.get("Present", 0)
        absent = stats.get("Absent", 0)

        stats_layout = QHBoxLayout()
        total_card = QFrame()
        total_card.setStyleSheet(f"background-color: #3498db; border-radius: 10px; padding: 15px;")
        total_lbl = QLabel(f"📊 Totaltotal")
        total_lbl.setStyleSheet("font-size: 18px; font-weight: bold; color: white;")
        stats_layout.addWidget(total_card)
        total_card_layout = QVBoxLayout(total_card)
        total_card_layout.addWidget(total_lbl)

        present_card = QFrame()
        present_card.setStyleSheet(f"background-color: #27ae60; border-radius: 10px; padding: 15px;")
        present_lbl = QLabel(f"✅ Present{present}")
        present_lbl.setStyleSheet("font-size: 18px; font-weight: bold; color: white;")
        stats_layout.addWidget(present_card)
        present_card_layout = QVBoxLayout(present_card)
        present_card_layout.addWidget(present_lbl)

        absent_card = QFrame()
        absent_card.setStyleSheet(f"background-color: #e74c3c; border-radius: 10px; padding: 15px;")
        absent_lbl = QLabel(f"❌ Absent{absent}")
        absent_lbl.setStyleSheet("font-size: 18px; font-weight: bold; color: white;")
        stats_layout.addWidget(absent_card)
        absent_card_layout = QVBoxLayout(absent_card)
        absent_card_layout.addWidget(absent_lbl)

        layout.addLayout(stats_layout)

        # Attendance table - only this student's records
        layout.addSpacing(15)
        table_label = QLabel("📋 Attendance Records")
        table_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #000000;")
        layout.addWidget(table_label)

        table = self._make_table(["Date", "Status"])
        cursor.execute("""
            SELECT date, status
            FROM attendance
            WHERE student_id = ?
            ORDER BY date DESC
        """, (self.student_id,))
        rows = cursor.fetchall()
        table.setRowCount(len(rows))
        for row_idx, row_data in enumerate(rows):
            item_date = QTableWidgetItem(row_data["date"])
            item_date.setFlags(item_date.flags() & ~Qt.ItemFlag.ItemIsEditable)
            table.setItem(row_idx, 0, item_date)
            item_status = QTableWidgetItem(row_data["status"])
            item_status.setFlags(item_status.flags() & ~Qt.ItemFlag.ItemIsEditable)
            if row_data["status"] == "Present":
                item_status.setBackground(Qt.GlobalColor.green)
                item_status.setForeground(Qt.GlobalColor.black)
            else:
                item_status.setBackground(Qt.GlobalColor.red)
                item_status.setForeground(Qt.GlobalColor.black)
            table.setItem(row_idx, 1, item_status)
        table.resizeColumnsToContents()
        layout.addWidget(table)

        if not rows:
            no_data = QLabel("No attendance records found for you.")
            no_data.setStyleSheet("font-size: 14px; color: #7f8c8d; padding: 10px;")
            layout.addWidget(no_data)

        return page

    # ── PAGE 3: ATTENDANCE ────────────────────────────────
    def create_attendance_page(self):
        page, layout = self._create_page_widget("📋 Attendance Management")

        # Controls
        controls = QHBoxLayout()
        controls.setSpacing(10)

        controls.addWidget(QLabel("Date:"))
        self.att_date = QDateEdit()
        self.att_date.setDate(QDate.currentDate())
        self.att_date.setCalendarPopup(True)
        self.att_date.setStyleSheet("padding: 6px; font-size: 14px; color: #000000; background-color: white;")
        controls.addWidget(self.att_date)

        controls.addWidget(QLabel("Student:"))
        self.att_student = QComboBox()
        self.att_student.setStyleSheet("color: #000000; background-color: white; padding: 6px;")
        self.att_student.view().setStyleSheet("color: #000000; background-color: white;")
        self._load_students_combo(self.att_student)
        controls.addWidget(self.att_student)

        controls.addWidget(QLabel("Status:"))
        self.att_status = QComboBox()
        self.att_status.setStyleSheet("color: #000000; background-color: white; padding: 6px;")
        self.att_status.view().setStyleSheet("color: #000000; background-color: white;")
        self.att_status.addItems(["Present", "Absent"])
        controls.addWidget(self.att_status)

        btn_mark = QPushButton("✅ Mark Attendance")
        btn_mark.setStyleSheet(self._btn_style("#27ae60"))
        btn_mark.clicked.connect(self.mark_attendance)
        controls.addWidget(btn_mark)

        btn_refresh = QPushButton("🔄 Refresh")
        btn_refresh.setStyleSheet(self._btn_style("#2980b9"))
        btn_refresh.clicked.connect(self._load_attendance_table)
        controls.addWidget(btn_refresh)

        layout.addLayout(controls)

        # Table
        self.att_table = self._make_table(["Student Name", "Date", "Status"])
        layout.addWidget(self.att_table)

        self._load_attendance_table()
        return page

    def _load_students_combo(self, combo):
        combo.clear()
        students = self.student_model.get_all()
        for s in students:
            combo.addItem(f"{s['name']} ({s['admission_no']})", s['id'])

    def mark_attendance(self):
        student_id = self.att_student.currentData()
        date_str = self.att_date.date().toString("yyyy-MM-dd")
        status = self.att_status.currentText()
        try:
            self.attendance_model.mark(student_id, date_str, status)
            QMessageBox.information(self, "Success", f"Attendance marked as {status}!")
            self._load_attendance_table()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed: {str(e)}")

    def _load_attendance_table(self):
        rows = self.attendance_model.get_all()
        self.att_table.setRowCount(len(rows))
        for row_idx, row_data in enumerate(rows):
            for col_idx, value in enumerate(row_data):
                item = QTableWidgetItem(str(value))
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                # Color code status
                if col_idx == 2:  # Status column
                    if value == "Present":
                        item.setBackground(Qt.GlobalColor.green)
                        item.setForeground(Qt.GlobalColor.black)
                    else:
                        item.setBackground(Qt.GlobalColor.red)
                        item.setForeground(Qt.GlobalColor.black)
                self.att_table.setItem(row_idx, col_idx, item)
        self.att_table.resizeColumnsToContents()

    # ── PAGE: RESULTS (Student view) ─────────────────────
    def create_results_page(self):
        """Student-only page showing their results and attendance."""
        page, layout = self._create_page_widget("📝 My Dashboard")

        # Welcome message
        greet = QLabel(f"Welcome, {self.username}! 👋")
        greet.setStyleSheet("font-size: 20px; font-weight: bold; color: #2c3e50;")
        layout.addWidget(greet)

        # My Results section
        results_label = QLabel("📊 My Exam Results")
        results_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #000000; padding-top: 15px;")
        layout.addWidget(results_label)

        table = self._make_table(["Exam Name", "Subject", "Grade", "Date"])
        # Load results for this student only
        cursor = Database().get_cursor()
        cursor.execute("""
            SELECT e.name, sub.name, r.grade, e.date
            FROM results r
            JOIN students s ON r.student_id = s.id
            JOIN subjects sub ON r.subject_id = sub.id
            JOIN exams e ON r.exam_id = e.id
            WHERE s.id = ?
            ORDER BY e.date DESC
        """, (self.student_id,))
        rows = cursor.fetchall()
        table.setRowCount(len(rows))
        for row_idx, row_data in enumerate(rows):
            for col_idx, value in enumerate(row_data):
                item = QTableWidgetItem(str(value))
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                table.setItem(row_idx, col_idx, item)
        table.resizeColumnsToContents()
        layout.addWidget(table)

        if not rows:
            no_data = QLabel("No results found for you yet.")
            no_data.setStyleSheet("font-size: 14px; color: #7f8c8d; padding: 10px;")
            layout.addWidget(no_data)

        # My Attendance Section
        layout.addSpacing(20)
        att_label = QLabel("📋 My Attendance")
        att_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #000000; padding-top: 10px;")
        layout.addWidget(att_label)

        att_table = self._make_table(["Date", "Status"])
        cursor.execute("""
            SELECT date, status
            FROM attendance
            WHERE student_id = ?
            ORDER BY date DESC
            LIMIT 20
        """, (self.student_id,))
        att_rows = cursor.fetchall()
        att_table.setRowCount(len(att_rows))
        for row_idx, row_data in enumerate(att_rows):
            item_date = QTableWidgetItem(row_data["date"])
            item_date.setFlags(item_date.flags() & ~Qt.ItemFlag.ItemIsEditable)
            att_table.setItem(row_idx, 0, item_date)
            item_status = QTableWidgetItem(row_data["status"])
            item_status.setFlags(item_status.flags() & ~Qt.ItemFlag.ItemIsEditable)
            if row_data["status"] == "Present":
                item_status.setBackground(Qt.GlobalColor.green)
                item_status.setForeground(Qt.GlobalColor.black)
            else:
                item_status.setBackground(Qt.GlobalColor.red)
                item_status.setForeground(Qt.GlobalColor.black)
            att_table.setItem(row_idx, 1, item_status)
        att_table.resizeColumnsToContents()
        layout.addWidget(att_table)

        if not att_rows:
            no_att = QLabel("No attendance records found for you yet.")
            no_att.setStyleSheet("font-size: 14px; color: #7f8c8d; padding: 10px;")
            layout.addWidget(no_att)

        return page

    # ── PAGE 4: EXAMS ─────────────────────────────────────
    def create_exam_page(self):
        page, layout = self._create_page_widget("📝 Exam Management")

        # ── Exam CRUD Section ──
        exam_crud_group = QGroupBox("Add / Edit Exam")
        exam_crud_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px; font-weight: bold; color: #000000;
                background-color: white; border-radius: 8px;
                padding: 15px; margin-top: 10px;
            }
            QGroupBox QLabel { color: #000000; font-weight: normal; }
            QGroupBox QLineEdit { color: #000000; background-color: white; border: 1px solid #ccc; padding: 6px; border-radius: 4px; }
        """)
        exam_form_layout = QGridLayout(exam_crud_group)

        exam_form_layout.addWidget(QLabel("Exam Name:"), 0, 0)
        self.exam_name_input = QLineEdit()
        self.exam_name_input.setPlaceholderText("e.g. Final Exam")
        exam_form_layout.addWidget(self.exam_name_input, 0, 1)

        exam_form_layout.addWidget(QLabel("Date:"), 0, 2)
        self.exam_date_input = QDateEdit()
        self.exam_date_input.setDate(QDate.currentDate())
        self.exam_date_input.setCalendarPopup(True)
        self.exam_date_input.setStyleSheet("color: #000000; background-color: white; padding: 6px;")
        exam_form_layout.addWidget(self.exam_date_input, 0, 3)

        exam_btn_layout = QHBoxLayout()
        btn_exam_add = QPushButton("➕ Add Exam")
        btn_exam_add.setStyleSheet(self._btn_style("#27ae60"))
        btn_exam_add.clicked.connect(self.add_exam)

        btn_exam_update = QPushButton("✏️ Update Exam")
        btn_exam_update.setStyleSheet(self._btn_style("#2980b9"))
        btn_exam_update.clicked.connect(self.update_exam)

        btn_exam_delete = QPushButton("🗑️ Delete Exam")
        btn_exam_delete.setStyleSheet(self._btn_style("#e74c3c"))
        btn_exam_delete.clicked.connect(self.delete_exam)

        btn_exam_clear = QPushButton("🔄 Clear")
        btn_exam_clear.setStyleSheet(self._btn_style("#95a5a6"))
        btn_exam_clear.clicked.connect(self.clear_exam_form)

        exam_btn_layout.addWidget(btn_exam_add)
        exam_btn_layout.addWidget(btn_exam_update)
        exam_btn_layout.addWidget(btn_exam_delete)
        exam_btn_layout.addWidget(btn_exam_clear)
        exam_form_layout.addLayout(exam_btn_layout, 1, 0, 1, 4)

        layout.addWidget(exam_crud_group)

        # Exams table
        self.exam_table = self._make_table(["ID", "Exam Name", "Date"])
        self.exam_table.itemClicked.connect(self._on_exam_selected)
        layout.addWidget(self.exam_table)
        self.selected_exam_id = None

        # ── Results Section ──
        layout.addSpacing(15)
        results_label = QLabel("📊 Exam Results")
        results_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #000000;")
        layout.addWidget(results_label)

        # Insert result form
        result_group = QGroupBox("Add Exam Result")
        result_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px; font-weight: bold; color: #000000;
                background-color: white; border-radius: 8px;
                padding: 15px; margin-top: 10px;
            }
            QGroupBox QLabel { color: #000000; font-weight: normal; }
            QGroupBox QComboBox { color: #000000; background-color: white; border: 1px solid #ccc; padding: 6px; border-radius: 4px; }
            QGroupBox QComboBox QAbstractItemView { color: #000000; background-color: white; selection-background-color: #3498db; selection-color: white; }
        """)
        result_form_layout = QGridLayout(result_group)

        result_form_layout.addWidget(QLabel("Student:"), 0, 0)
        self.result_student = QComboBox()
        self._load_students_combo(self.result_student)
        result_form_layout.addWidget(self.result_student, 0, 1)

        result_form_layout.addWidget(QLabel("Subject:"), 0, 2)
        self.result_subject = QComboBox()
        self._load_subjects_combo(self.result_subject)
        result_form_layout.addWidget(self.result_subject, 0, 3)

        result_form_layout.addWidget(QLabel("Grade:"), 1, 0)
        self.result_grade = QComboBox()
        self.result_grade.addItems(["A+", "A", "A-", "B+", "B", "B-", "C+", "C", "D", "F"])
        result_form_layout.addWidget(self.result_grade, 1, 1)

        result_form_layout.addWidget(QLabel("Exam:"), 1, 2)
        self.result_exam_combo = QComboBox()
        result_form_layout.addWidget(self.result_exam_combo, 1, 3)

        result_btn_layout = QHBoxLayout()
        btn_add_result = QPushButton("➕ Add Result")
        btn_add_result.setStyleSheet(self._btn_style("#27ae60"))
        btn_add_result.clicked.connect(self.add_result)
        result_btn_layout.addWidget(btn_add_result)

        btn_refresh_results = QPushButton("🔄 Refresh Results")
        btn_refresh_results.setStyleSheet(self._btn_style("#2980b9"))
        btn_refresh_results.clicked.connect(self._load_result_table)
        result_btn_layout.addWidget(btn_refresh_results)

        result_form_layout.addLayout(result_btn_layout, 2, 0, 1, 4)

        layout.addWidget(result_group)

        # Results table
        self.result_table = self._make_table(["Exam Name", "Student ID", "Class", "Subject", "Grade", "Date"])
        layout.addWidget(self.result_table)

        self._load_exam_table()
        self._load_result_table()
        return page

    def _load_exam_table(self):
        """Load exams from DB into the exam table and result exam combo."""
        rows = self.exam_model.get_all()
        self.exam_table.setRowCount(len(rows))
        for row_idx, exam in enumerate(rows):
            self.exam_table.setItem(row_idx, 0, QTableWidgetItem(str(exam["id"])))
            item_name = QTableWidgetItem(exam["name"])
            item_name.setFlags(item_name.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.exam_table.setItem(row_idx, 1, item_name)
            item_date = QTableWidgetItem(exam["date"])
            item_date.setFlags(item_date.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.exam_table.setItem(row_idx, 2, item_date)
        self.exam_table.resizeColumnsToContents()

        # Update result exam combo
        self.result_exam_combo.clear()
        for ex in rows:
            self.result_exam_combo.addItem(f"{ex['name']} ({ex['date']})", ex['id'])

    def _on_exam_selected(self, item):
        row = item.row()
        self.selected_exam_id = int(self.exam_table.item(row, 0).text())
        self.exam_name_input.setText(self.exam_table.item(row, 1).text())
        date_str = self.exam_table.item(row, 2).text()
        parts = date_str.split("-")
        if len(parts) == 3:
            d = QDate(int(parts[0]), int(parts[1]), int(parts[2]))
            self.exam_date_input.setDate(d)

    def add_exam(self):
        name = self.exam_name_input.text().strip()
        date_str = self.exam_date_input.date().toString("yyyy-MM-dd")
        if not name:
            QMessageBox.warning(self, "Error", "Exam name is required.")
            return
        try:
            self.exam_model.add(name, date_str)
            QMessageBox.information(self, "Success", "Exam added!")
            self.clear_exam_form()
            self._load_exam_table()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed: {str(e)}")

    def update_exam(self):
        if not self.selected_exam_id:
            QMessageBox.warning(self, "Error", "Select an exam from the table first.")
            return
        name = self.exam_name_input.text().strip()
        date_str = self.exam_date_input.date().toString("yyyy-MM-dd")
        try:
            self.exam_model.update(self.selected_exam_id, name, date_str)
            QMessageBox.information(self, "Success", "Exam updated!")
            self.clear_exam_form()
            self._load_exam_table()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed: {str(e)}")

    def delete_exam(self):
        if not self.selected_exam_id:
            QMessageBox.warning(self, "Error", "Select an exam first.")
            return
        reply = QMessageBox.question(self, "Confirm", "Delete this exam and all its results?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self.exam_model.delete(self.selected_exam_id)
            self.clear_exam_form()
            self._load_exam_table()
            self._load_result_table()

    def clear_exam_form(self):
        self.exam_name_input.clear()
        self.exam_date_input.setDate(QDate.currentDate())
        self.selected_exam_id = None

    def _load_result_table(self):
        rows = self.result_model.get_all()
        self.result_table.setRowCount(len(rows))
        for row_idx, row_data in enumerate(rows):
            for col_idx, value in enumerate(row_data):
                item = QTableWidgetItem(str(value))
                item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsEditable)
                self.result_table.setItem(row_idx, col_idx, item)
        self.result_table.resizeColumnsToContents()

    def add_result(self):
        student_id = self.result_student.currentData()
        subject_id = self.result_subject.currentData()
        grade = self.result_grade.currentText()
        exam_id = self.result_exam_combo.currentData()
        try:
            self.result_model.add(student_id, subject_id, grade, exam_id)
            QMessageBox.information(self, "Success", "Result added!")
            self._load_result_table()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed: {str(e)}")
        

    # ── PAGE 5: CLASSES ───────────────────────────────────
    def create_class_page(self):
        page, layout = self._create_page_widget("📚 Class Management")

        # Form
        form_group = QGroupBox("Add / Edit Class")
        form_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px; font-weight: bold; color: #000000;
                background-color: white; border-radius: 8px;
                padding: 15px; margin-top: 10px;
            }
            QGroupBox QLabel { color: #000000; font-weight: normal; }
            QGroupBox QLineEdit { color: #000000; background-color: white; border: 1px solid #ccc; padding: 6px; border-radius: 4px; }
        """)
        form_layout = QGridLayout(form_group)

        form_layout.addWidget(QLabel("Class Name:"), 0, 0)
        self.class_name_input = QLineEdit()
        self.class_name_input.setPlaceholderText("e.g. 10")
        form_layout.addWidget(self.class_name_input, 0, 1)

        btn_layout = QHBoxLayout()
        btn_add = QPushButton("➕ Add Class")
        btn_add.setStyleSheet(self._btn_style("#27ae60"))
        btn_add.clicked.connect(self.add_class)

        btn_update = QPushButton("✏️ Update")
        btn_update.setStyleSheet(self._btn_style("#2980b9"))
        btn_update.clicked.connect(self.update_class)

        btn_delete = QPushButton("🗑️ Delete")
        btn_delete.setStyleSheet(self._btn_style("#e74c3c"))
        btn_delete.clicked.connect(self.delete_class)

        btn_clear = QPushButton("🔄 Clear")
        btn_clear.setStyleSheet(self._btn_style("#95a5a6"))
        btn_clear.clicked.connect(self.clear_class_form)

        btn_layout.addWidget(btn_add)
        btn_layout.addWidget(btn_update)
        btn_layout.addWidget(btn_delete)
        btn_layout.addWidget(btn_clear)
        form_layout.addLayout(btn_layout, 1, 0, 1, 2)

        layout.addWidget(form_group)

        # Table
        self.class_table = self._make_table(["ID", "Class Name"])
        self.class_table.itemClicked.connect(self._on_class_selected)
        layout.addWidget(self.class_table)

        self._load_class_table()
        self.selected_class_id = None
        return page

    def _load_class_table(self):
        rows = self.class_model.get_all()
        self.class_table.setRowCount(len(rows))
        for row_idx, cls in enumerate(rows):
            self.class_table.setItem(row_idx, 0, QTableWidgetItem(str(cls["id"])))
            item_name = QTableWidgetItem(cls["name"])
            item_name.setFlags(item_name.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.class_table.setItem(row_idx, 1, item_name)
        self.class_table.resizeColumnsToContents()

    def _on_class_selected(self, item):
        row = item.row()
        self.selected_class_id = int(self.class_table.item(row, 0).text())
        self.class_name_input.setText(self.class_table.item(row, 1).text())

    def add_class(self):
        name = self.class_name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Error", "Class name is required.")
            return
        try:
            self.class_model.add(name)
            QMessageBox.information(self, "Success", "Class added!")
            self.clear_class_form()
            self._load_class_table()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed: {str(e)}")

    def update_class(self):
        if not self.selected_class_id:
            QMessageBox.warning(self, "Error", "Select a class first.")
            return
        name = self.class_name_input.text().strip()
        try:
            self.class_model.update(self.selected_class_id, name)
            QMessageBox.information(self, "Success", "Class updated!")
            self.clear_class_form()
            self._load_class_table()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed: {str(e)}")

    def delete_class(self):
        if not self.selected_class_id:
            QMessageBox.warning(self, "Error", "Select a class first.")
            return
        reply = QMessageBox.question(self, "Confirm", "Delete this class?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self.class_model.delete(self.selected_class_id)
            self.clear_class_form()
            self._load_class_table()

    def clear_class_form(self):
        self.class_name_input.clear()
        self.selected_class_id = None

    # ── PAGE 6: SUBJECTS ─────────────────────────────────
    def create_subject_page(self):
        page, layout = self._create_page_widget("📖 Subject Management")

        # Form
        form_group = QGroupBox("Add / Edit Subject")
        form_group.setStyleSheet("""
            QGroupBox {
                font-size: 14px; font-weight: bold; color: #000000;
                background-color: white; border-radius: 8px;
                padding: 15px; margin-top: 10px;
            }
            QGroupBox QLabel { color: #000000; font-weight: normal; }
            QGroupBox QLineEdit { color: #000000; background-color: white; border: 1px solid #ccc; padding: 6px; border-radius: 4px; }
        """)
        form_layout = QGridLayout(form_group)

        form_layout.addWidget(QLabel("Subject Name:"), 0, 0)
        self.subject_name_input = QLineEdit()
        self.subject_name_input.setPlaceholderText("e.g. Mathematics")
        form_layout.addWidget(self.subject_name_input, 0, 1)

        btn_layout = QHBoxLayout()
        btn_add = QPushButton("➕ Add Subject")
        btn_add.setStyleSheet(self._btn_style("#27ae60"))
        btn_add.clicked.connect(self.add_subject)

        btn_update = QPushButton("✏️ Update")
        btn_update.setStyleSheet(self._btn_style("#2980b9"))
        btn_update.clicked.connect(self.update_subject)

        btn_delete = QPushButton("🗑️ Delete")
        btn_delete.setStyleSheet(self._btn_style("#e74c3c"))
        btn_delete.clicked.connect(self.delete_subject)

        btn_clear = QPushButton("🔄 Clear")
        btn_clear.setStyleSheet(self._btn_style("#95a5a6"))
        btn_clear.clicked.connect(self.clear_subject_form)

        btn_layout.addWidget(btn_add)
        btn_layout.addWidget(btn_update)
        btn_layout.addWidget(btn_delete)
        btn_layout.addWidget(btn_clear)
        form_layout.addLayout(btn_layout, 1, 0, 1, 2)

        layout.addWidget(form_group)

        # Table
        self.subject_table = self._make_table(["ID", "Subject Name"])
        self.subject_table.itemClicked.connect(self._on_subject_selected)
        layout.addWidget(self.subject_table)

        self._load_subject_table()
        self.selected_subject_id = None
        return page

    def _load_subject_table(self):
        rows = self.subject_model.get_all()
        self.subject_table.setRowCount(len(rows))
        for row_idx, subj in enumerate(rows):
            self.subject_table.setItem(row_idx, 0, QTableWidgetItem(str(subj["id"])))
            item_name = QTableWidgetItem(subj["name"])
            item_name.setFlags(item_name.flags() & ~Qt.ItemFlag.ItemIsEditable)
            self.subject_table.setItem(row_idx, 1, item_name)
        self.subject_table.resizeColumnsToContents()

    def _on_subject_selected(self, item):
        row = item.row()
        self.selected_subject_id = int(self.subject_table.item(row, 0).text())
        self.subject_name_input.setText(self.subject_table.item(row, 1).text())

    def add_subject(self):
        name = self.subject_name_input.text().strip()
        if not name:
            QMessageBox.warning(self, "Error", "Subject name is required.")
            return
        try:
            self.subject_model.add(name)
            QMessageBox.information(self, "Success", "Subject added!")
            self.clear_subject_form()
            self._load_subject_table()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed: {str(e)}")

    def update_subject(self):
        if not self.selected_subject_id:
            QMessageBox.warning(self, "Error", "Select a subject first.")
            return
        name = self.subject_name_input.text().strip()
        try:
            self.subject_model.update(self.selected_subject_id, name)
            QMessageBox.information(self, "Success", "Subject updated!")
            self.clear_subject_form()
            self._load_subject_table()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed: {str(e)}")

    def delete_subject(self):
        if not self.selected_subject_id:
            QMessageBox.warning(self, "Error", "Select a subject first.")
            return
        reply = QMessageBox.question(self, "Confirm", "Delete this subject?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            self.subject_model.delete(self.selected_subject_id)
            self.clear_subject_form()
            self._load_subject_table()

    def clear_subject_form(self):
        self.subject_name_input.clear()
        self.selected_subject_id = None


# ──────────────────────────────────────────────────────────
# NOTE: DO NOT RUN THIS FILE DIRECTLY
# Execute the root app.py instead:
#   cd /path/to/school_management/.. && python3 app.py
# ──────────────────────────────────────────────────────────

