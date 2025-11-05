# import sqlite3
# from PyQt5.QtWidgets import (
#     QWidget, QVBoxLayout, QLabel, QHBoxLayout, QLineEdit,
#     QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
#     QFormLayout, QDialog, QSpinBox, QComboBox, QTextEdit, QApplication
# )
# from PyQt5.QtCore import Qt, QDateTime
# from PyQt5.QtGui import QFont

# DB_FILE = "hospital.db"


# class PatientsDB:
#     """SQLite helper for patients table."""
#     def __init__(self, dbfile=DB_FILE):
#         self.conn = sqlite3.connect(dbfile)
#         self.conn.row_factory = sqlite3.Row
#         self._init_table()

#     def _init_table(self):
#         c = self.conn.cursor()
#         c.execute("""
#             CREATE TABLE IF NOT EXISTS patients (
#                 id INTEGER PRIMARY KEY AUTOINCREMENT,
#                 name TEXT NOT NULL,
#                 age INTEGER,
#                 gender TEXT,
#                 phone TEXT,
#                 address TEXT,
#                 notes TEXT,
#                 created_at TEXT
#             )
#         """)
#         self.conn.commit()

#     def add_patient(self, name, age, gender, phone, address, notes):
#         c = self.conn.cursor()
#         c.execute(
#             "INSERT INTO patients (name, age, gender, phone, address, notes, created_at) VALUES (?,?,?,?,?,?,?)",
#             (name, age, gender, phone, address, notes, QDateTime.currentDateTime().toString(Qt.ISODate))
#         )
#         self.conn.commit()
#         return c.lastrowid

#     def update_patient(self, pid, name, age, gender, phone, address, notes):
#         c = self.conn.cursor()
#         c.execute(
#             "UPDATE patients SET name=?, age=?, gender=?, phone=?, address=?, notes=? WHERE id=?",
#             (name, age, gender, phone, address, notes, pid)
#         )
#         self.conn.commit()

#     def delete_patient(self, pid):
#         c = self.conn.cursor()
#         c.execute("DELETE FROM patients WHERE id=?", (pid,))
#         self.conn.commit()

#     def list_patients(self, search=None):
#         c = self.conn.cursor()
#         if search:
#             q = f"%{search}%"
#             c.execute("SELECT * FROM patients WHERE name LIKE ? OR phone LIKE ? ORDER BY id DESC", (q, q))
#         else:
#             c.execute("SELECT * FROM patients ORDER BY id DESC")
#         return c.fetchall()

#     def get_patient(self, pid):
#         c = self.conn.cursor()
#         c.execute("SELECT * FROM patients WHERE id=?", (pid,))
#         return c.fetchone()

#     def close(self):
#         self.conn.close()


# class PatientFormDialog(QDialog):
#     """Dialog for adding/editing a patient."""
#     def __init__(self, parent=None, data=None):
#         super().__init__(parent)
#         self.setWindowTitle("Patient" + (" - Edit" if data else " - Add"))
#         self.setModal(True)
#         self.data = data or {}
#         self.init_ui()

#     def init_ui(self):
#         layout = QVBoxLayout()
#         form = QFormLayout()

#         self.name_in = QLineEdit(self.data.get("name", ""))
#         self.age_in = QSpinBox()
#         self.age_in.setRange(0, 150)
#         self.age_in.setValue(int(self.data.get("age", 0)) if self.data.get("age") is not None else 0)

#         self.gender_in = QComboBox()
#         self.gender_in.addItems(["Male", "Female", "Other"])
#         if self.data.get("gender"):
#             idx = self.gender_in.findText(self.data.get("gender"))
#             if idx >= 0:
#                 self.gender_in.setCurrentIndex(idx)

#         self.phone_in = QLineEdit(self.data.get("phone", ""))
#         self.address_in = QLineEdit(self.data.get("address", ""))
#         self.notes_in = QTextEdit(self.data.get("notes", ""))
#         self.notes_in.setMaximumHeight(80)

#         form.addRow("Name:", self.name_in)
#         form.addRow("Age:", self.age_in)
#         form.addRow("Gender:", self.gender_in)
#         form.addRow("Phone:", self.phone_in)
#         form.addRow("Address:", self.address_in)
#         form.addRow("Notes:", self.notes_in)

#         layout.addLayout(form)

#         btn_layout = QHBoxLayout()
#         save_btn = QPushButton("Save")
#         cancel_btn = QPushButton("Cancel")
#         save_btn.clicked.connect(self.accept)
#         cancel_btn.clicked.connect(self.reject)
#         btn_layout.addWidget(save_btn)
#         btn_layout.addWidget(cancel_btn)
#         layout.addLayout(btn_layout)

#         self.setLayout(layout)
#         self.resize(420, 320)

#     def get_data(self):
#         return {
#             "name": self.name_in.text().strip(),
#             "age": self.age_in.value(),
#             "gender": self.gender_in.currentText(),
#             "phone": self.phone_in.text().strip(),
#             "address": self.address_in.text().strip(),
#             "notes": self.notes_in.toPlainText().strip()
#         }


# class PatientsPage(QWidget):
#     def __init__(self):
#         super().__init__()
#         self.db = PatientsDB()
#         self.init_ui()
#         self.load_patients()

#     def init_ui(self):
#         main_layout = QVBoxLayout()
#         main_layout.setContentsMargins(20, 20, 20, 20)
#         main_layout.setSpacing(12)

#         # Header
#         title = QLabel("🧍 Patient Records Management")
#         title.setAlignment(Qt.AlignCenter)
#         title.setFont(QFont("Segoe UI", 18, QFont.Bold))
#         title.setStyleSheet("color: #0078D7;")
#         main_layout.addWidget(title)

#         # Top controls: search + add
#         controls = QHBoxLayout()
#         self.search_input = QLineEdit()
#         self.search_input.setPlaceholderText("Search by name or phone...")
#         self.search_input.returnPressed.connect(self.on_search)
#         search_btn = QPushButton("Search")
#         search_btn.clicked.connect(self.on_search)
#         clear_btn = QPushButton("Clear")
#         clear_btn.clicked.connect(self.on_clear_search)
#         add_btn = QPushButton("Add Patient")
#         add_btn.clicked.connect(self.on_add_patient)

#         for w in (search_btn, clear_btn, add_btn):
#             w.setMinimumHeight(36)
#             w.setStyleSheet("background-color:#0078D7;color:white;border-radius:6px;")
#         self.search_input.setMinimumHeight(36)

#         controls.addWidget(self.search_input, stretch=1)
#         controls.addWidget(search_btn)
#         controls.addWidget(clear_btn)
#         controls.addSpacing(10)
#         controls.addWidget(add_btn)
#         main_layout.addLayout(controls)

#         # Table of patients
#         self.table = QTableWidget(0, 6)
#         self.table.setHorizontalHeaderLabels(["ID", "Name", "Age", "Gender", "Phone", "Address"])
#         header = self.table.horizontalHeader()
#         header.setSectionResizeMode(1, QHeaderView.Stretch)
#         header.setSectionResizeMode(5, QHeaderView.Stretch)
#         self.table.setSelectionBehavior(self.table.SelectRows)
#         self.table.setEditTriggers(self.table.NoEditTriggers)
#         self.table.doubleClicked.connect(self.on_edit_selected)
#         main_layout.addWidget(self.table, stretch=1)

#         # Bottom buttons: edit / delete / refresh / export
#         bottom = QHBoxLayout()
#         edit_btn = QPushButton("Edit Selected")
#         delete_btn = QPushButton("Delete Selected")
#         refresh_btn = QPushButton("Refresh")
#         export_btn = QPushButton("Export CSV")

#         for w in (edit_btn, delete_btn, refresh_btn, export_btn):
#             w.setMinimumHeight(36)
#             w.setStyleSheet("background-color:#f0f0f0;color:#222;border-radius:6px;")

#         # connect to correct handlers
#         edit_btn.clicked.connect(self.on_edit_selected)
#         delete_btn.clicked.connect(self.on_delete_selected)
#         refresh_btn.clicked.connect(self.on_refresh)  # use on_refresh so search is cleared
#         export_btn.clicked.connect(self.export_csv_placeholder)

#         bottom.addWidget(edit_btn)
#         bottom.addWidget(delete_btn)
#         bottom.addWidget(refresh_btn)
#         bottom.addStretch(1)
#         bottom.addWidget(export_btn)
#         main_layout.addLayout(bottom)

#         self.setLayout(main_layout)

#     # --- Actions / Handlers ---

#     def on_refresh(self):
#         """Clear search and reload all rows."""
#         self.search_input.clear()
#         self.load_patients()

#     def on_search(self):
#         term = self.search_input.text().strip()
#         self.load_patients(search=term)

#     def on_clear_search(self):
#         self.search_input.clear()
#         self.load_patients()

#     def on_add_patient(self):
#         dlg = PatientFormDialog(self)
#         if dlg.exec_() == QDialog.Accepted:
#             data = dlg.get_data()
#             if not data["name"]:
#                 QMessageBox.warning(self, "Validation", "Patient name is required.")
#                 return
#             self.db.add_patient(data["name"], data["age"], data["gender"],
#                                 data["phone"], data["address"], data["notes"])
#             QMessageBox.information(self, "Saved", "Patient added successfully.")
#             self.load_patients()

#     def on_edit_selected(self):
#         row = self.table.currentRow()
#         if row < 0:
#             QMessageBox.warning(self, "Select", "Select a patient row to edit.")
#             return

#         pid_item = self.table.item(row, 0)
#         if not pid_item:
#             QMessageBox.warning(self, "Error", "Could not determine patient ID.")
#             return

#         try:
#             pid = int(pid_item.text())
#         except ValueError:
#             QMessageBox.warning(self, "Error", "Invalid patient ID value.")
#             return

#         rec = self.db.get_patient(pid)
#         if not rec:
#             QMessageBox.warning(self, "Error", "Patient not found in database.")
#             self.load_patients()
#             return

#         dlg = PatientFormDialog(self, data=dict(rec))
#         if dlg.exec_() == QDialog.Accepted:
#             new = dlg.get_data()
#             if not new["name"]:
#                 QMessageBox.warning(self, "Validation", "Patient name is required.")
#                 return
#             self.db.update_patient(pid, new["name"], new["age"], new["gender"],
#                                    new["phone"], new["address"], new["notes"])
#             QMessageBox.information(self, "Updated", "Patient updated successfully.")
#             self.load_patients()

#     def on_delete_selected(self):
#         row = self.table.currentRow()
#         if row < 0:
#             QMessageBox.warning(self, "Select", "Select a patient row to delete.")
#             return

#         pid_item = self.table.item(row, 0)
#         if not pid_item:
#             QMessageBox.warning(self, "Error", "Could not determine patient ID.")
#             return

#         try:
#             pid = int(pid_item.text())
#         except ValueError:
#             QMessageBox.warning(self, "Error", "Invalid patient ID value.")
#             return

#         reply = QMessageBox.question(
#             self, "Confirm Delete",
#             f"Are you sure you want to delete patient ID {pid}?",
#             QMessageBox.Yes | QMessageBox.No
#         )
#         if reply == QMessageBox.Yes:
#             try:
#                 self.db.delete_patient(pid)
#                 QMessageBox.information(self, "Deleted", f"Patient ID {pid} deleted.")
#                 self.load_patients()
#             except Exception as e:
#                 QMessageBox.critical(self, "Error", f"Failed to delete patient:\n{e}")

#     # --- Data Loading ---
#     def load_patients(self, search=None):
#         """Clear and re-populate table from DB. Always called after CRUD ops."""
#         rows = self.db.list_patients(search)
#         self.table.setRowCount(0)
#         for r in rows:
#             row_idx = self.table.rowCount()
#             self.table.insertRow(row_idx)
#             self.table.setItem(row_idx, 0, QTableWidgetItem(str(r["id"])))
#             self.table.setItem(row_idx, 1, QTableWidgetItem(r["name"]))
#             self.table.setItem(row_idx, 2, QTableWidgetItem(str(r["age"] if r["age"] is not None else "")))
#             self.table.setItem(row_idx, 3, QTableWidgetItem(r["gender"] or ""))
#             self.table.setItem(row_idx, 4, QTableWidgetItem(r["phone"] or ""))
#             self.table.setItem(row_idx, 5, QTableWidgetItem(r["address"] or ""))
#         self.table.clearSelection()

#     def export_csv_placeholder(self):
#         QMessageBox.information(self, "Export", "CSV export not implemented yet.")


# # Run standalone for testing
# if __name__ == "__main__":
#     import sys
#     app = QApplication(sys.argv)
#     w = PatientsPage()
#     w.show()
#     sys.exit(app.exec_())




import sqlite3
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QHBoxLayout, QLineEdit,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
    QMessageBox, QFormLayout, QDialog, QSpinBox, QComboBox, QTextEdit
)
from PyQt5.QtCore import Qt, QDateTime
from PyQt5.QtGui import QFont

DB_FILE = "hospital.db"

# ------------------ DATABASE HANDLER ------------------
class PatientsDB:
    def __init__(self, dbfile=DB_FILE):
        self.conn = sqlite3.connect(dbfile)
        self.conn.row_factory = sqlite3.Row
        self._init_table()

    def _init_table(self):
        c = self.conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age INTEGER,
                gender TEXT,
                phone TEXT,
                address TEXT,
                notes TEXT,
                created_at TEXT
            )
        """)
        self.conn.commit()

    def add_patient(self, name, age, gender, phone, address, notes):
        c = self.conn.cursor()
        c.execute(
            "INSERT INTO patients (name, age, gender, phone, address, notes, created_at) VALUES (?,?,?,?,?,?,?)",
            (name, age, gender, phone, address, notes, QDateTime.currentDateTime().toString(Qt.ISODate))
        )
        self.conn.commit()

    def update_patient(self, pid, name, age, gender, phone, address, notes):
        c = self.conn.cursor()
        c.execute(
            "UPDATE patients SET name=?, age=?, gender=?, phone=?, address=?, notes=? WHERE id=?",
            (name, age, gender, phone, address, notes, pid)
        )
        self.conn.commit()

    def delete_patient(self, pid):
        c = self.conn.cursor()
        c.execute("DELETE FROM patients WHERE id=?", (pid,))
        self.conn.commit()

    def list_patients(self, search=None):
        c = self.conn.cursor()
        if search:
            q = f"%{search}%"
            c.execute("SELECT * FROM patients WHERE name LIKE ? OR phone LIKE ? ORDER BY id DESC", (q, q))
        else:
            c.execute("SELECT * FROM patients ORDER BY id DESC")
        return c.fetchall()

    def get_patient(self, pid):
        c = self.conn.cursor()
        c.execute("SELECT * FROM patients WHERE id=?", (pid,))
        return c.fetchone()

    def close(self):
        self.conn.close()

# ------------------ ADD/EDIT DIALOG ------------------
class PatientFormDialog(QDialog):
    def __init__(self, parent=None, data=None):
        super().__init__(parent)
        self.setWindowTitle("Patient Form")
        self.data = data or {}
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        form = QFormLayout()

        self.name_in = QLineEdit(self.data.get("name", ""))
        self.age_in = QSpinBox()
        self.age_in.setRange(0, 120)
        self.age_in.setValue(self.data.get("age", 0))
        self.gender_in = QComboBox()
        self.gender_in.addItems(["Male", "Female", "Other"])
        if self.data.get("gender"):
            idx = self.gender_in.findText(self.data.get("gender"))
            if idx >= 0:
                self.gender_in.setCurrentIndex(idx)
        self.phone_in = QLineEdit(self.data.get("phone", ""))
        self.address_in = QLineEdit(self.data.get("address", ""))
        self.notes_in = QTextEdit(self.data.get("notes", ""))

        form.addRow("Name:", self.name_in)
        form.addRow("Age:", self.age_in)
        form.addRow("Gender:", self.gender_in)
        form.addRow("Phone:", self.phone_in)
        form.addRow("Address:", self.address_in)
        form.addRow("Notes:", self.notes_in)
        layout.addLayout(form)

        btn_layout = QHBoxLayout()
        save_btn = QPushButton("💾 Save")
        cancel_btn = QPushButton("❌ Cancel")
        save_btn.setStyleSheet("background-color:#28a745;color:white;border-radius:6px;padding:6px 12px;")
        cancel_btn.setStyleSheet("background-color:#dc3545;color:white;border-radius:6px;padding:6px 12px;")
        save_btn.clicked.connect(self.accept)
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)

        self.setLayout(layout)
        self.resize(400, 300)

    def get_data(self):
        return {
            "name": self.name_in.text(),
            "age": self.age_in.value(),
            "gender": self.gender_in.currentText(),
            "phone": self.phone_in.text(),
            "address": self.address_in.text(),
            "notes": self.notes_in.toPlainText()
        }

# ------------------ MAIN PATIENTS PAGE ------------------
class PatientsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.db = PatientsDB()
        self.init_ui()
        self.load_patients()

    def init_ui(self):
        main = QVBoxLayout()

        title = QLabel("🏥 Patient Management System")
        title.setFont(QFont("Segoe UI", 18, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color:#0078D7;")
        main.addWidget(title)

        # Search + Add
        controls = QHBoxLayout()
        self.search_in = QLineEdit()
        self.search_in.setPlaceholderText("🔍 Search by name or phone...")
        search_btn = QPushButton("Search")
        clear_btn = QPushButton("Clear")
        add_btn = QPushButton("➕ Add Patient")

        # Styling buttons
        for b, color in [(search_btn, "#0078D7"), (clear_btn, "#6c757d"), (add_btn, "#28a745")]:
            b.setStyleSheet(f"""
                QPushButton {{
                    background-color:{color};
                    color:white;
                    border-radius:6px;
                    padding:8px 14px;
                }}
                QPushButton:hover {{
                    background-color:#004e9e;
                }}
            """)
        self.search_in.setMinimumHeight(36)

        search_btn.clicked.connect(self.on_search)
        clear_btn.clicked.connect(self.on_clear)
        add_btn.clicked.connect(self.on_add)

        controls.addWidget(self.search_in)
        controls.addWidget(search_btn)
        controls.addWidget(clear_btn)
        controls.addWidget(add_btn)
        main.addLayout(controls)

        # Table
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(["ID", "Name", "Age", "Gender", "Phone", "Address"])
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(5, QHeaderView.Stretch)
        self.table.setSelectionBehavior(self.table.SelectRows)
        self.table.setEditTriggers(self.table.NoEditTriggers)
        main.addWidget(self.table)

        # Action Buttons
        actions = QHBoxLayout()
        edit_btn = QPushButton("✏️ Edit")
        del_btn = QPushButton("🗑 Delete")
        ref_btn = QPushButton("🔄 Refresh")

        for b, color in [(edit_btn, "#ffc107"), (del_btn, "#dc3545"), (ref_btn, "#17a2b8")]:
            b.setStyleSheet(f"""
                QPushButton {{
                    background-color:{color};
                    color:white;
                    border-radius:6px;
                    padding:8px 14px;
                }}
                QPushButton:hover {{
                    opacity:0.9;
                }}
            """)

        edit_btn.clicked.connect(self.on_edit)
        del_btn.clicked.connect(self.on_delete)
        ref_btn.clicked.connect(self.load_patients)

        actions.addWidget(edit_btn)
        actions.addWidget(del_btn)
        actions.addWidget(ref_btn)
        main.addLayout(actions)

        self.setLayout(main)
        self.setStyleSheet("background-color:#f9f9f9;")

    # ------------------ Event Handlers ------------------
    def on_add(self):
        dlg = PatientFormDialog(self)
        if dlg.exec_() == QDialog.Accepted:
            data = dlg.get_data()
            if not data["name"]:
                QMessageBox.warning(self, "Validation", "Name required!")
                return
            self.db.add_patient(**data)
            QMessageBox.information(self, "Saved", "Patient added successfully.")
            self.load_patients()

    def on_edit(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Select", "Select a patient first.")
            return
        pid = int(self.table.item(row, 0).text())
        rec = self.db.get_patient(pid)
        dlg = PatientFormDialog(self, dict(rec))
        if dlg.exec_() == QDialog.Accepted:
            self.db.update_patient(pid, **dlg.get_data())
            QMessageBox.information(self, "Updated", "Patient updated.")
            self.load_patients()

    def on_delete(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Select", "Select a patient to delete.")
            return
        pid = int(self.table.item(row, 0).text())
        reply = QMessageBox.question(self, "Confirm", f"Delete patient ID {pid}?",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.db.delete_patient(pid)
            QMessageBox.information(self, "Deleted", "Patient record deleted.")
            self.load_patients()

    def on_search(self):
        text = self.search_in.text().strip()
        self.load_patients(text if text else None)

    def on_clear(self):
        self.search_in.clear()
        self.load_patients()

    def load_patients(self, search=None):
        self.table.setRowCount(0)
        for row in self.db.list_patients(search):
            r = self.table.rowCount()
            self.table.insertRow(r)
            self.table.setItem(r, 0, QTableWidgetItem(str(row["id"])))
            self.table.setItem(r, 1, QTableWidgetItem(row["name"]))
            self.table.setItem(r, 2, QTableWidgetItem(str(row["age"])))
            self.table.setItem(r, 3, QTableWidgetItem(row["gender"]))
            self.table.setItem(r, 4, QTableWidgetItem(row["phone"]))
            self.table.setItem(r, 5, QTableWidgetItem(row["address"]))

# ------------------ RUN APP ------------------
if __name__ == "__main__":
    import sys
    from PyQt5.QtWidgets import QApplication
    app = QApplication(sys.argv)
    win = PatientsPage()
    win.show()
    sys.exit(app.exec_())
