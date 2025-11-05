# File: appointments_page.py
import sqlite3
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QLineEdit, QHBoxLayout, QMessageBox, QHeaderView,
    QDateEdit, QTimeEdit
)
from PyQt5.QtCore import Qt, QDate, QTime
from PyQt5.QtGui import QFont
import sys


class AppointmentsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Hospital Appointment System")
        self.resize(900, 600)

        # Connect to SQLite database
        self.conn = sqlite3.connect("hospital.db")
        self.create_table()

        # Main layout
        main_layout = QVBoxLayout()

        # Title
        title = QLabel("📅 Appointment Management System")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Arial", 18, QFont.Bold))
        main_layout.addWidget(title)

        # --- Form Layout ---
        form_layout = QHBoxLayout()

        self.patient_input = QLineEdit()
        self.patient_input.setPlaceholderText("Patient Name")

        self.doctor_input = QLineEdit()
        self.doctor_input.setPlaceholderText("Doctor Name")

        self.date_input = QDateEdit()
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setCalendarPopup(True)

        self.time_input = QTimeEdit()
        self.time_input.setTime(QTime.currentTime())

        self.reason_input = QLineEdit()
        self.reason_input.setPlaceholderText("Reason (optional)")

        form_layout.addWidget(self.patient_input)
        form_layout.addWidget(self.doctor_input)
        form_layout.addWidget(self.date_input)
        form_layout.addWidget(self.time_input)
        form_layout.addWidget(self.reason_input)
        main_layout.addLayout(form_layout)

        # --- Button Layout ---
        button_layout = QHBoxLayout()
        add_btn = QPushButton("Add Appointment")
        add_btn.clicked.connect(self.add_appointment)

        delete_btn = QPushButton("Delete Appointment")
        delete_btn.clicked.connect(self.delete_appointment)

        refresh_btn = QPushButton("Refresh List")
        refresh_btn.clicked.connect(self.load_appointments)

        button_layout.addWidget(add_btn)
        button_layout.addWidget(delete_btn)
        button_layout.addWidget(refresh_btn)
        main_layout.addLayout(button_layout)

        # --- Table Setup ---
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "ID", "Patient Name", "Doctor Name", "Date", "Time", "Reason"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        main_layout.addWidget(self.table)

        # Set layout
        self.setLayout(main_layout)
        self.load_appointments()

    # --------------------------------------------------------------------
    # Database Functions
    # --------------------------------------------------------------------
    def create_table(self):
        """Create the appointments table if it doesn't exist."""
        c = self.conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_name TEXT NOT NULL,
                doctor_name TEXT NOT NULL,
                date TEXT NOT NULL,
                time TEXT NOT NULL,
                reason TEXT
            )
        """)
        self.conn.commit()

    # --------------------------------------------------------------------
    # CRUD Operations
    # --------------------------------------------------------------------
    def add_appointment(self):
        """Add a new appointment."""
        patient = self.patient_input.text().strip()
        doctor = self.doctor_input.text().strip()
        date = self.date_input.date().toString("yyyy-MM-dd")
        time = self.time_input.time().toString("HH:mm")
        reason = self.reason_input.text().strip()

        if not patient or not doctor:
            QMessageBox.warning(self, "Missing Fields", "Patient and Doctor names are required.")
            return

        try:
            c = self.conn.cursor()
            c.execute("""
                INSERT INTO appointments (patient_name, doctor_name, date, time, reason)
                VALUES (?, ?, ?, ?, ?)
            """, (patient, doctor, date, time, reason))
            self.conn.commit()

            QMessageBox.information(self, "Success", "Appointment added successfully!")
            self.clear_inputs()
            self.load_appointments()
        except Exception as e:
            QMessageBox.critical(self, "Database Error", f"Error adding appointment:\n{e}")

    def delete_appointment(self):
        """Delete the selected appointment."""
        selected_row = self.table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "No Selection", "Please select an appointment to delete.")
            return

        appointment_id = self.table.item(selected_row, 0).text()
        confirm = QMessageBox.question(
            self, "Confirm Delete",
            "Are you sure you want to delete this appointment?",
            QMessageBox.Yes | QMessageBox.No
        )

        if confirm == QMessageBox.Yes:
            try:
                c = self.conn.cursor()
                c.execute("DELETE FROM appointments WHERE id = ?", (appointment_id,))
                self.conn.commit()
                QMessageBox.information(self, "Deleted", "Appointment deleted successfully.")
                self.load_appointments()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Error deleting appointment:\n{e}")

    def load_appointments(self):
        """Load all appointments into the table."""
        try:
            c = self.conn.cursor()
            c.execute("SELECT * FROM appointments ORDER BY date DESC, time ASC")
            data = c.fetchall()

            self.table.setRowCount(0)
            for row_index, row_data in enumerate(data):
                self.table.insertRow(row_index)
                for col_index, value in enumerate(row_data):
                    self.table.setItem(row_index, col_index, QTableWidgetItem(str(value)))

        except sqlite3.OperationalError as e:
            QMessageBox.critical(self, "Error", f"Database error:\n{e}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Unexpected error:\n{e}")

    # --------------------------------------------------------------------
    # Utility Functions
    # --------------------------------------------------------------------
    def clear_inputs(self):
        """Reset all input fields."""
        self.patient_input.clear()
        self.doctor_input.clear()
        self.reason_input.clear()
        self.date_input.setDate(QDate.currentDate())
        self.time_input.setTime(QTime.currentTime())


# ------------------------------------------------------------------------
# Main App Runner (for standalone testing)
# ------------------------------------------------------------------------
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = AppointmentsPage()
    window.show()
    sys.exit(app.exec_())
