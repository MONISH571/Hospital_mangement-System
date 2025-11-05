# Modules/doctors_page.py
import sqlite3
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QHBoxLayout, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox, QFormLayout,
    QDialog, QComboBox, QDateEdit, QTimeEdit, QSpinBox, QTextEdit
)
from PyQt5.QtCore import Qt, QDate, QTime, QDateTime
from PyQt5.QtGui import QFont

DB_FILE = "hospital.db"


# ----------------- DB helper for doctors/schedules/appointments -----------------
class DoctorsDB:
    def __init__(self, dbfile=DB_FILE):
        self.conn = sqlite3.connect(dbfile)
        self.conn.row_factory = sqlite3.Row
        self._init_tables()

    def _init_tables(self):
        c = self.conn.cursor()
        # doctors table
        c.execute("""
            CREATE TABLE IF NOT EXISTS doctors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                specialization TEXT,
                phone TEXT,
                notes TEXT,
                created_at TEXT
            )
        """)
        # schedules table (availability)
        c.execute("""
            CREATE TABLE IF NOT EXISTS schedules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                doctor_id INTEGER NOT NULL,
                day_of_week TEXT NOT NULL,        -- e.g. Mon, Tue
                start_time TEXT NOT NULL,        -- HH:MM
                end_time TEXT NOT NULL,          -- HH:MM
                location TEXT,
                FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE CASCADE
            )
        """)
        # appointments table (assign doctor to patient)
        c.execute("""
            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                doctor_id INTEGER NOT NULL,
                appointment_date TEXT NOT NULL,  -- YYYY-MM-DD
                appointment_time TEXT NOT NULL,  -- HH:MM
                reason TEXT,
                created_at TEXT,
                FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
                FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE CASCADE
            )
        """)
        self.conn.commit()

    # doctors CRUD
    def add_doctor(self, name, specialization, phone, notes):
        c = self.conn.cursor()
        c.execute(
            "INSERT INTO doctors (name, specialization, phone, notes, created_at) VALUES (?,?,?,?,?)",
            (name, specialization, phone, notes, QDateTime.currentDateTime().toString(Qt.ISODate))
        )
        self.conn.commit()
        return c.lastrowid

    def update_doctor(self, doc_id, name, specialization, phone, notes):
        c = self.conn.cursor()
        c.execute(
            "UPDATE doctors SET name=?, specialization=?, phone=?, notes=? WHERE id=?",
            (name, specialization, phone, notes, doc_id)
        )
        self.conn.commit()

    def delete_doctor(self, doc_id):
        c = self.conn.cursor()
        c.execute("DELETE FROM doctors WHERE id=?", (doc_id,))
        self.conn.commit()

    def list_doctors(self):
        c = self.conn.cursor()
        c.execute("SELECT * FROM doctors ORDER BY id DESC")
        return c.fetchall()

    def get_doctor(self, doc_id):
        c = self.conn.cursor()
        c.execute("SELECT * FROM doctors WHERE id=?", (doc_id,))
        return c.fetchone()

    # schedules CRUD
    def add_schedule(self, doctor_id, day, start_time, end_time, location):
        c = self.conn.cursor()
        c.execute(
            "INSERT INTO schedules (doctor_id, day_of_week, start_time, end_time, location) VALUES (?,?,?,?,?)",
            (doctor_id, day, start_time, end_time, location)
        )
        self.conn.commit()
        return c.lastrowid

    def delete_schedule(self, sched_id):
        c = self.conn.cursor()
        c.execute("DELETE FROM schedules WHERE id=?", (sched_id,))
        self.conn.commit()

    def list_schedules_for_doctor(self, doctor_id):
        c = self.conn.cursor()
        c.execute("SELECT * FROM schedules WHERE doctor_id=? ORDER BY id", (doctor_id,))
        return c.fetchall()

    def list_all_schedules(self):
        c = self.conn.cursor()
        c.execute("""
            SELECT s.id, s.doctor_id, d.name as doctor_name, s.day_of_week, s.start_time, s.end_time, s.location
            FROM schedules s
            JOIN doctors d ON d.id = s.doctor_id
            ORDER BY d.name, s.day_of_week
        """)
        return c.fetchall()

    # appointments
    def add_appointment(self, patient_id, doctor_id, appt_date, appt_time, reason):
        c = self.conn.cursor()
        c.execute(
            "INSERT INTO appointments (patient_id, doctor_id, appointment_date, appointment_time, reason, created_at) VALUES (?,?,?,?,?,?)",
            (patient_id, doctor_id, appt_date, appt_time, reason, QDateTime.currentDateTime().toString(Qt.ISODate))
        )
        self.conn.commit()
        return c.lastrowid

    def list_appointments_for_doctor(self, doctor_id, date=None):
        c = self.conn.cursor()
        if date:
            c.execute("SELECT * FROM appointments WHERE doctor_id=? AND appointment_date=? ORDER BY appointment_time", (doctor_id, date))
        else:
            c.execute("SELECT * FROM appointments WHERE doctor_id=? ORDER BY appointment_date, appointment_time", (doctor_id,))
        return c.fetchall()

    def close(self):
        self.conn.close()


# ----------------- small helper to read patients for dropdown -----------------
def list_patients_simple(dbfile=DB_FILE):
    conn = sqlite3.connect(dbfile)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT id, name FROM patients ORDER BY id DESC")
    rows = c.fetchall()
    conn.close()
    return rows


# ----------------- Dialogs -----------------
class DoctorFormDialog(QDialog):
    def __init__(self, parent=None, data=None):
        super().__init__(parent)
        self.setWindowTitle("Doctor - Add / Edit")
        self.data = data or {}
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        form = QFormLayout()

        self.name_in = QLineEdit(self.data.get("name", ""))
        self.spec_in = QLineEdit(self.data.get("specialization", ""))
        self.phone_in = QLineEdit(self.data.get("phone", ""))
        self.notes_in = QTextEdit(self.data.get("notes", ""))

        form.addRow("Name:", self.name_in)
        form.addRow("Specialization:", self.spec_in)
        form.addRow("Phone:", self.phone_in)
        form.addRow("Notes:", self.notes_in)

        layout.addLayout(form)
        btnbox = QHBoxLayout()
        save = QPushButton("Save")
        cancel = QPushButton("Cancel")
        save.clicked.connect(self.accept)
        cancel.clicked.connect(self.reject)
        btnbox.addWidget(save)
        btnbox.addWidget(cancel)
        layout.addLayout(btnbox)
        self.setLayout(layout)
        self.resize(420, 260)

    def get_data(self):
        return {
            "name": self.name_in.text().strip(),
            "specialization": self.spec_in.text().strip(),
            "phone": self.phone_in.text().strip(),
            "notes": self.notes_in.toPlainText().strip()
        }


class ScheduleFormDialog(QDialog):
    def __init__(self, parent=None, doctors=None):
        super().__init__(parent)
        self.setWindowTitle("Add Schedule Entry")
        self.doctors = doctors or []
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        form = QFormLayout()

        self.doctor_combo = QComboBox()
        for d in self.doctors:
            self.doctor_combo.addItem(f"{d['name']} (#{d['id']})", d['id'])

        self.day_combo = QComboBox()
        self.day_combo.addItems(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])

        self.start_time = QTimeEdit(QTime.currentTime())
        self.start_time.setDisplayFormat("HH:mm")
        self.end_time = QTimeEdit(QTime.currentTime().addSecs(3600))
        self.end_time.setDisplayFormat("HH:mm")
        self.location_in = QLineEdit()

        form.addRow("Doctor:", self.doctor_combo)
        form.addRow("Day:", self.day_combo)
        form.addRow("Start Time:", self.start_time)
        form.addRow("End Time:", self.end_time)
        form.addRow("Location:", self.location_in)

        layout.addLayout(form)

        btnbox = QHBoxLayout()
        add_btn = QPushButton("Add")
        cancel = QPushButton("Cancel")
        add_btn.clicked.connect(self.accept)
        cancel.clicked.connect(self.reject)
        btnbox.addWidget(add_btn)
        btnbox.addWidget(cancel)
        layout.addLayout(btnbox)

        self.setLayout(layout)
        self.resize(420, 220)

    def get_data(self):
        return {
            "doctor_id": self.doctor_combo.currentData(),
            "day": self.day_combo.currentText(),
            "start_time": self.start_time.time().toString("HH:mm"),
            "end_time": self.end_time.time().toString("HH:mm"),
            "location": self.location_in.text().strip()
        }


class AssignDoctorDialog(QDialog):
    """Assign a doctor to an existing patient (creates appointment)"""
    def __init__(self, parent=None, doctors=None):
        super().__init__(parent)
        self.setWindowTitle("Assign Doctor to Patient")
        self.doctors = doctors or []
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        form = QFormLayout()

        # patient dropdown from patients table
        self.patient_combo = QComboBox()
        for p in list_patients_simple():
            self.patient_combo.addItem(f"{p['name']} (#{p['id']})", p['id'])

        self.doctor_combo = QComboBox()
        for d in self.doctors:
            self.doctor_combo.addItem(f"{d['name']} - {d['specialization']} (#{d['id']})", d['id'])

        self.date_edit = QDateEdit(QDate.currentDate())
        self.date_edit.setDisplayFormat("yyyy-MM-dd")
        self.time_edit = QTimeEdit(QTime.currentTime())
        self.time_edit.setDisplayFormat("HH:mm")
        self.reason_in = QTextEdit()
        self.reason_in.setMaximumHeight(80)

        form.addRow("Patient:", self.patient_combo)
        form.addRow("Doctor:", self.doctor_combo)
        form.addRow("Date:", self.date_edit)
        form.addRow("Time:", self.time_edit)
        form.addRow("Reason:", self.reason_in)

        layout.addLayout(form)
        btns = QHBoxLayout()
        ok = QPushButton("Assign")
        cancel = QPushButton("Cancel")
        ok.clicked.connect(self.accept)
        cancel.clicked.connect(self.reject)
        btns.addWidget(ok)
        btns.addWidget(cancel)
        layout.addLayout(btns)
        self.setLayout(layout)
        self.resize(480, 300)

    def get_data(self):
        return {
            "patient_id": self.patient_combo.currentData(),
            "doctor_id": self.doctor_combo.currentData(),
            "date": self.date_edit.date().toString("yyyy-MM-dd"),
            "time": self.time_edit.time().toString("HH:mm"),
            "reason": self.reason_in.toPlainText().strip()
        }


# ----------------- DoctorsPage UI -----------------
class DoctorsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.db = DoctorsDB()
        self.init_ui()
        self.load_doctors()
        self.load_schedules()

    def init_ui(self):
        main = QVBoxLayout()
        main.setContentsMargins(20, 20, 20, 20)
        title = QLabel("👨‍⚕️ Doctor Scheduling")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color:#0078D7;")
        main.addWidget(title)

        # top controls (doctor CRUD)
        top = QHBoxLayout()
        self.search_doctor = QLineEdit()
        self.search_doctor.setPlaceholderText("Search doctors by name...")
        btn_search = QPushButton("Search")
        btn_clear = QPushButton("Clear")
        btn_add_doc = QPushButton("Add Doctor")
        btn_edit_doc = QPushButton("Edit Selected")
        btn_del_doc = QPushButton("Delete Selected")

        for b in (btn_search, btn_clear, btn_add_doc, btn_edit_doc, btn_del_doc):
            b.setMinimumHeight(34)
            b.setStyleSheet("background-color:#0078D7;color:white;border-radius:6px;")

        btn_search.clicked.connect(self.on_search_doctor)
        btn_clear.clicked.connect(self.on_clear_search)
        btn_add_doc.clicked.connect(self.on_add_doctor)
        btn_edit_doc.clicked.connect(self.on_edit_doctor)
        btn_del_doc.clicked.connect(self.on_delete_doctor)

        top.addWidget(self.search_doctor)
        top.addWidget(btn_search)
        top.addWidget(btn_clear)
        top.addWidget(btn_add_doc)
        top.addWidget(btn_edit_doc)
        top.addWidget(btn_del_doc)
        main.addLayout(top)

        # middle layout: doctors table + schedule table
        mid = QHBoxLayout()

        # doctors table
        left = QVBoxLayout()
        self.doctors_table = QTableWidget(0, 4)
        self.doctors_table.setHorizontalHeaderLabels(["ID", "Name", "Specialization", "Phone"])
        self.doctors_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.doctors_table.setSelectionBehavior(self.doctors_table.SelectRows)
        self.doctors_table.doubleClicked.connect(self.on_edit_doctor)
        left.addWidget(QLabel("Doctors"))
        left.addWidget(self.doctors_table)
        mid.addLayout(left, 2)

        # schedules controls and table
        right = QVBoxLayout()
        sched_controls = QHBoxLayout()
        btn_add_sched = QPushButton("Add Schedule")
        btn_del_sched = QPushButton("Delete Schedule")
        btn_assign = QPushButton("Assign to Patient")
        for b in (btn_add_sched, btn_del_sched, btn_assign):
            b.setMinimumHeight(34)
            b.setStyleSheet("background-color:#28a745;color:white;border-radius:6px;")
        btn_add_sched.clicked.connect(self.on_add_schedule)
        btn_del_sched.clicked.connect(self.on_delete_schedule)
        btn_assign.clicked.connect(self.on_assign_doctor)
        sched_controls.addWidget(btn_add_sched)
        sched_controls.addWidget(btn_del_sched)
        sched_controls.addWidget(btn_assign)
        right.addLayout(sched_controls)

        self.schedules_table = QTableWidget(0, 6)
        self.schedules_table.setHorizontalHeaderLabels(["SchedID", "DoctorID", "Doctor", "Day", "Start", "End"])
        self.schedules_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.schedules_table.setSelectionBehavior(self.schedules_table.SelectRows)
        right.addWidget(QLabel("Schedules"))
        right.addWidget(self.schedules_table)
        mid.addLayout(right, 3)

        main.addLayout(mid)
        self.setLayout(main)

    # ---------- Loaders ----------
    def load_doctors(self, filter_text=None):
        self.doctors_table.setRowCount(0)
        rows = self.db.list_doctors()
        for r in rows:
            if filter_text and filter_text.lower() not in r["name"].lower():
                continue
            i = self.doctors_table.rowCount()
            self.doctors_table.insertRow(i)
            self.doctors_table.setItem(i, 0, QTableWidgetItem(str(r["id"])))
            self.doctors_table.setItem(i, 1, QTableWidgetItem(r["name"]))
            self.doctors_table.setItem(i, 2, QTableWidgetItem(r["specialization"] or ""))
            self.doctors_table.setItem(i, 3, QTableWidgetItem(r["phone"] or ""))
        self.doctors_table.clearSelection()

    def load_schedules(self):
        self.schedules_table.setRowCount(0)
        rows = self.db.list_all_schedules()
        for r in rows:
            i = self.schedules_table.rowCount()
            self.schedules_table.insertRow(i)
            self.schedules_table.setItem(i, 0, QTableWidgetItem(str(r["id"])))
            self.schedules_table.setItem(i, 1, QTableWidgetItem(str(r["doctor_id"])))
            self.schedules_table.setItem(i, 2, QTableWidgetItem(r["doctor_name"]))
            self.schedules_table.setItem(i, 3, QTableWidgetItem(r["day_of_week"]))
            self.schedules_table.setItem(i, 4, QTableWidgetItem(r["start_time"]))
            self.schedules_table.setItem(i, 5, QTableWidgetItem(r["end_time"]))
        self.schedules_table.clearSelection()

    # ---------- Doctor handlers ----------
    def on_add_doctor(self):
        dlg = DoctorFormDialog(self)
        if dlg.exec_() == QDialog.Accepted:
            data = dlg.get_data()
            if not data["name"]:
                QMessageBox.warning(self, "Validation", "Doctor name is required.")
                return
            self.db.add_doctor(data["name"], data["specialization"], data["phone"], data["notes"])
            QMessageBox.information(self, "Saved", "Doctor added.")
            self.load_doctors()
            self.load_schedules()

    def on_edit_doctor(self):
        row = self.doctors_table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Select", "Select a doctor to edit.")
            return
        doc_id = int(self.doctors_table.item(row, 0).text())
        rec = self.db.get_doctor(doc_id)
        dlg = DoctorFormDialog(self, data=rec)
        if dlg.exec_() == QDialog.Accepted:
            d = dlg.get_data()
            self.db.update_doctor(doc_id, d["name"], d["specialization"], d["phone"], d["notes"])
            QMessageBox.information(self, "Updated", "Doctor updated.")
            self.load_doctors()
            self.load_schedules()

    def on_delete_doctor(self):
        row = self.doctors_table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Select", "Select a doctor to delete.")
            return
        doc_id = int(self.doctors_table.item(row, 0).text())
        reply = QMessageBox.question(self, "Confirm Delete", f"Delete doctor ID {doc_id}?", QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.db.delete_doctor(doc_id)
            QMessageBox.information(self, "Deleted", "Doctor removed.")
            self.load_doctors()
            self.load_schedules()

    # ---------- Schedule handlers ----------
    def on_add_schedule(self):
        doctors = [dict(r) for r in self.db.list_doctors()]
        if not doctors:
            QMessageBox.warning(self, "No Doctors", "Add a doctor first.")
            return
        dlg = ScheduleFormDialog(self, doctors=doctors)
        if dlg.exec_() == QDialog.Accepted:
            s = dlg.get_data()
            self.db.add_schedule(s["doctor_id"], s["day"], s["start_time"], s["end_time"], s["location"])
            QMessageBox.information(self, "Saved", "Schedule entry added.")
            self.load_schedules()

    def on_delete_schedule(self):
        row = self.schedules_table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Select", "Select a schedule row to delete.")
            return
        sched_id = int(self.schedules_table.item(row, 0).text())
        reply = QMessageBox.question(self, "Confirm Delete", f"Delete schedule ID {sched_id}?", QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.db.delete_schedule(sched_id)
            QMessageBox.information(self, "Deleted", "Schedule removed.")
            self.load_schedules()

    # ---------- Assign doctor to patient (appointment) ----------
    def on_assign_doctor(self):
        doctors = [dict(r) for r in self.db.list_doctors()]
        if not doctors:
            QMessageBox.warning(self, "No Doctors", "Add a doctor first.")
            return
        dlg = AssignDoctorDialog(self, doctors=doctors)
        if dlg.exec_() == QDialog.Accepted:
            data = dlg.get_data()
            # basic validation
            if not data["patient_id"] or not data["doctor_id"]:
                QMessageBox.warning(self, "Validation", "Patient and doctor must be selected.")
                return
            self.db.add_appointment(data["patient_id"], data["doctor_id"], data["date"], data["time"], data["reason"])
            QMessageBox.information(self, "Assigned", "Appointment created.")
            # optional: could show appointments table or notify doctor schedule

    # ---------- Search ----------
    def on_search_doctor(self):
        txt = self.search_doctor.text().strip()
        self.load_doctors(filter_text=txt)

    def on_clear_search(self):
        self.search_doctor.clear()
        self.load_doctors()


# If run directly for testing:
if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication
    app = QApplication(sys.argv)
    w = DoctorsPage()
    w.show()
    sys.exit(app.exec_())
