# File: billings_page.py
import sqlite3
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QComboBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QDateEdit, QFrame
)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont, QPalette, QColor

DB_FILE = "hospital.db"

class BillingsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.conn = sqlite3.connect(DB_FILE)
        self.create_table()
        self.init_ui()
        self.load_bills()

    # ---------------- Database Setup ---------------- #
    def create_table(self):
        c = self.conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS billing (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_name TEXT NOT NULL,
                service TEXT NOT NULL,
                amount REAL NOT NULL,
                status TEXT NOT NULL,
                date TEXT NOT NULL
            )
        """)
        self.conn.commit()

    # ---------------- UI Layout ---------------- #
    def init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        # Header
        header = QLabel("💰 Billing Management System")
        header.setAlignment(Qt.AlignCenter)
        header.setFont(QFont("Segoe UI", 18, QFont.Bold))
        header.setStyleSheet("""
            QLabel {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #0078D7, stop:1 #00B0F0);
                color: white;
                padding: 12px;
                border-radius: 8px;
            }
        """)
        layout.addWidget(header)

        # --- Input Section --- #
        form = QHBoxLayout()
        form.setSpacing(10)

        self.patient_input = QLineEdit()
        self.patient_input.setPlaceholderText("Patient Name")

        self.service_input = QLineEdit()
        self.service_input.setPlaceholderText("Service Provided")

        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("Amount (₹)")

        self.status_input = QComboBox()
        self.status_input.addItems(["Paid", "Pending"])

        self.date_input = QDateEdit()
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setCalendarPopup(True)

        for widget in [self.patient_input, self.service_input, self.amount_input, self.status_input, self.date_input]:
            widget.setStyleSheet("""
                QLineEdit, QComboBox, QDateEdit {
                    border: 2px solid #0078D7;
                    border-radius: 6px;
                    padding: 6px;
                    font-size: 13px;
                }
                QLineEdit:focus, QComboBox:focus, QDateEdit:focus {
                    border-color: #00B0F0;
                }
            """)

        form.addWidget(self.patient_input)
        form.addWidget(self.service_input)
        form.addWidget(self.amount_input)
        form.addWidget(self.status_input)
        form.addWidget(self.date_input)
        layout.addLayout(form)

        # --- Buttons Section --- #
        btns = QHBoxLayout()
        btns.setSpacing(12)

        add_btn = QPushButton("➕ Add Bill")
        delete_btn = QPushButton("🗑️ Delete Bill")
        refresh_btn = QPushButton("🔄 Refresh")
        total_btn = QPushButton("💵 Show Total")

        for b in (add_btn, delete_btn, refresh_btn, total_btn):
            b.setCursor(Qt.PointingHandCursor)
            b.setFont(QFont("Segoe UI", 10, QFont.Bold))
            b.setStyleSheet("""
                QPushButton {
                    background-color: #0078D7;
                    color: white;
                    padding: 8px 14px;
                    border: none;
                    border-radius: 8px;
                }
                QPushButton:hover {
                    background-color: #00B0F0;
                }
            """)
        btns.addWidget(add_btn)
        btns.addWidget(delete_btn)
        btns.addWidget(refresh_btn)
        btns.addWidget(total_btn)
        layout.addLayout(btns)

        add_btn.clicked.connect(self.add_bill)
        delete_btn.clicked.connect(self.delete_bill)
        refresh_btn.clicked.connect(self.load_bills)
        total_btn.clicked.connect(self.show_total)

        # --- Table Section --- #
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(
            ["ID", "Patient", "Service", "Amount", "Status", "Date"]
        )
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: #F7F9FB;
                border: 1px solid #0078D7;
                border-radius: 8px;
            }
            QHeaderView::section {
                background-color: #0078D7;
                color: white;
                font-weight: bold;
                padding: 6px;
            }
            QTableWidget::item:hover {
                background-color: #E0F3FF;
            }
        """)
        self.table.setAlternatingRowColors(True)
        self.table.setAlternatingRowColors(True)
        self.table.setFont(QFont("Segoe UI", 10))
        layout.addWidget(self.table)

        self.setLayout(layout)

    # ---------------- Add Bill ---------------- #
    def add_bill(self):
        patient = self.patient_input.text().strip()
        service = self.service_input.text().strip()
        amount = self.amount_input.text().strip()
        status = self.status_input.currentText()
        date = self.date_input.date().toString("yyyy-MM-dd")

        if not patient or not service or not amount:
            QMessageBox.warning(self, "Missing Data", "Please fill in all fields.")
            return

        try:
            amount_val = float(amount)
        except ValueError:
            QMessageBox.warning(self, "Invalid Input", "Amount must be a number.")
            return

        c = self.conn.cursor()
        c.execute("""
            INSERT INTO billing (patient_name, service, amount, status, date)
            VALUES (?, ?, ?, ?, ?)
        """, (patient, service, amount_val, status, date))
        self.conn.commit()

        QMessageBox.information(self, "Success", "Bill added successfully!")
        self.clear_inputs()
        self.load_bills()

    # ---------------- Load Bills ---------------- #
    def load_bills(self):
        c = self.conn.cursor()
        c.execute("SELECT * FROM billing ORDER BY date DESC")
        rows = c.fetchall()

        self.table.setRowCount(0)
        for row in rows:
            r = self.table.rowCount()
            self.table.insertRow(r)
            for i, value in enumerate(row):
                self.table.setItem(r, i, QTableWidgetItem(str(value)))

    # ---------------- Delete Bill ---------------- #
    def delete_bill(self):
        selected = self.table.currentRow()
        if selected < 0:
            QMessageBox.warning(self, "Select Row", "Please select a bill to delete.")
            return

        bill_id = self.table.item(selected, 0).text()
        confirm = QMessageBox.question(
            self, "Confirm Delete", "Are you sure you want to delete this bill?",
            QMessageBox.Yes | QMessageBox.No
        )
        if confirm == QMessageBox.Yes:
            c = self.conn.cursor()
            c.execute("DELETE FROM billing WHERE id = ?", (bill_id,))
            self.conn.commit()
            QMessageBox.information(self, "Deleted", "Bill deleted successfully.")
            self.load_bills()

    # ---------------- Show Total ---------------- #
    def show_total(self):
        c = self.conn.cursor()
        c.execute("SELECT SUM(amount) FROM billing")
        total = c.fetchone()[0] or 0.0
        QMessageBox.information(self, "Total Billing", f"💰 Total Revenue: ₹{total:.2f}")

    # ---------------- Helpers ---------------- #
    def clear_inputs(self):
        self.patient_input.clear()
        self.service_input.clear()
        self.amount_input.clear()
        self.status_input.setCurrentIndex(0)
        self.date_input.setDate(QDate.currentDate())


# ---------------- Standalone Run ---------------- #
if __name__ == "__main__":
    from PyQt5.QtWidgets import QApplication
    import sys
    app = QApplication(sys.argv)
    win = BillingsPage()
    win.show()
    sys.exit(app.exec_())
