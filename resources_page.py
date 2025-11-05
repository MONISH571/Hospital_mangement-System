import sqlite3
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QComboBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QMessageBox, QDialog, QFormLayout
)
from PyQt5.QtCore import Qt

DB_FILE = "hospital.db"


# ---------------- Database Class ---------------- #
class ResourcesDB:
    def __init__(self, dbfile=DB_FILE):
        self.conn = sqlite3.connect(dbfile)
        self.conn.row_factory = sqlite3.Row
        self._init_table()

    def _init_table(self):
        c = self.conn.cursor()
        c.execute("""
            CREATE TABLE IF NOT EXISTS resources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                resource_type TEXT NOT NULL,
                name TEXT NOT NULL,
                status TEXT NOT NULL,
                assigned_to TEXT
            )
        """)
        self.conn.commit()

    def add_resource(self, rtype, name, status, assigned):
        c = self.conn.cursor()
        c.execute("INSERT INTO resources (resource_type, name, status, assigned_to) VALUES (?,?,?,?)",
                  (rtype, name, status, assigned))
        self.conn.commit()

    def update_resource(self, rid, rtype, name, status, assigned):
        c = self.conn.cursor()
        c.execute("""
            UPDATE resources
            SET resource_type=?, name=?, status=?, assigned_to=?
            WHERE id=?
        """, (rtype, name, status, assigned, rid))
        self.conn.commit()

    def delete_resource(self, rid):
        c = self.conn.cursor()
        c.execute("DELETE FROM resources WHERE id=?", (rid,))
        self.conn.commit()

    def list_resources(self):
        c = self.conn.cursor()
        c.execute("SELECT * FROM resources ORDER BY resource_type ASC")
        return c.fetchall()


# ---------------- Dialog for Add/Edit ---------------- #
class ResourceForm(QDialog):
    def __init__(self, parent=None, data=None):
        super().__init__(parent)
        self.setWindowTitle("Add Resource" if not data else "Edit Resource")
        self.data = data or {}
        self.init_ui()

    def init_ui(self):
        layout = QFormLayout()

        self.type_in = QComboBox()
        self.type_in.addItems(["Room", "Bed", "Equipment"])
        if self.data.get("resource_type"):
            idx = self.type_in.findText(self.data["resource_type"])
            if idx >= 0:
                self.type_in.setCurrentIndex(idx)

        self.name_in = QLineEdit(self.data.get("name", ""))
        self.status_in = QComboBox()
        self.status_in.addItems(["Available", "Occupied", "Maintenance"])
        if self.data.get("status"):
            idx = self.status_in.findText(self.data["status"])
            if idx >= 0:
                self.status_in.setCurrentIndex(idx)

        self.assigned_in = QLineEdit(self.data.get("assigned_to", ""))

        layout.addRow("Resource Type:", self.type_in)
        layout.addRow("Resource Name:", self.name_in)
        layout.addRow("Status:", self.status_in)
        layout.addRow("Assigned To (Patient):", self.assigned_in)

        btn_layout = QHBoxLayout()
        save_btn = QPushButton("Save")
        cancel_btn = QPushButton("Cancel")
        save_btn.clicked.connect(self.accept)
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addRow(btn_layout)

        self.setLayout(layout)
        self.resize(400, 250)

    def get_data(self):
        return {
            "resource_type": self.type_in.currentText(),
            "name": self.name_in.text().strip(),
            "status": self.status_in.currentText(),
            "assigned_to": self.assigned_in.text().strip()
        }


# ---------------- Main Page ---------------- #
class ResourcesPage(QWidget):
    def __init__(self):
        super().__init__()
        self.db = ResourcesDB()
        self.init_ui()
        self.load_resources()

    def init_ui(self):
        layout = QVBoxLayout()

        title = QLabel("🏥 Resource Management")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size:20px;font-weight:bold;color:#0078D7;")
        layout.addWidget(title)

        # Top Buttons
        top = QHBoxLayout()
        add_btn = QPushButton("Add Resource")
        edit_btn = QPushButton("Edit Resource")
        delete_btn = QPushButton("Delete Resource")
        refresh_btn = QPushButton("Refresh")

        for b in (add_btn, edit_btn, delete_btn, refresh_btn):
            b.setStyleSheet("background-color:#0078D7;color:white;padding:6px 12px;border-radius:5px;")

        add_btn.clicked.connect(self.add_resource)
        edit_btn.clicked.connect(self.edit_resource)
        delete_btn.clicked.connect(self.delete_resource)
        refresh_btn.clicked.connect(self.load_resources)

        top.addWidget(add_btn)
        top.addWidget(edit_btn)
        top.addWidget(delete_btn)
        top.addStretch(1)
        top.addWidget(refresh_btn)
        layout.addLayout(top)

        # Table
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["ID", "Type", "Name", "Status", "Assigned To"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(self.table.SelectRows)
        self.table.setEditTriggers(self.table.NoEditTriggers)
        layout.addWidget(self.table)

        self.setLayout(layout)

    def load_resources(self):
        rows = self.db.list_resources()
        self.table.setRowCount(0)
        for r in rows:
            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(str(r["id"])))
            self.table.setItem(row, 1, QTableWidgetItem(r["resource_type"]))
            self.table.setItem(row, 2, QTableWidgetItem(r["name"]))
            self.table.setItem(row, 3, QTableWidgetItem(r["status"]))
            self.table.setItem(row, 4, QTableWidgetItem(r["assigned_to"] or ""))

    def add_resource(self):
        dlg = ResourceForm(self)
        if dlg.exec_() == QDialog.Accepted:
            d = dlg.get_data()
            if not d["name"]:
                QMessageBox.warning(self, "Error", "Resource name is required.")
                return
            self.db.add_resource(d["resource_type"], d["name"], d["status"], d["assigned_to"])
            QMessageBox.information(self, "Success", "Resource added successfully!")
            self.load_resources()

    def edit_resource(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Select", "Please select a resource to edit.")
            return
        rid = int(self.table.item(row, 0).text())
        rec = [r for r in self.db.list_resources() if r["id"] == rid][0]
        dlg = ResourceForm(self, dict(rec))
        if dlg.exec_() == QDialog.Accepted:
            d = dlg.get_data()
            self.db.update_resource(rid, d["resource_type"], d["name"], d["status"], d["assigned_to"])
            QMessageBox.information(self, "Updated", "Resource updated successfully!")
            self.load_resources()

    def delete_resource(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Select", "Please select a resource to delete.")
            return
        rid = int(self.table.item(row, 0).text())
        reply = QMessageBox.question(self, "Confirm", "Are you sure to delete this resource?",
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.db.delete_resource(rid)
            QMessageBox.information(self, "Deleted", "Resource deleted successfully.")
            self.load_resources()


# ---------------- Standalone Test ---------------- #
if __name__ == "__main__":
    from PyQt5.QtWidgets import QApplication
    import sys

    app = QApplication(sys.argv)
    w = ResourcesPage()
    w.show()
    sys.exit(app.exec_())
