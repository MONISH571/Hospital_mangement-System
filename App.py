import sys
from PyQt5.QtWidgets import (
    QMainWindow, QVBoxLayout, QWidget, QLabel, QApplication,
    QHBoxLayout, QPushButton, QStackedWidget
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from Modules.common_functions import dynamic_font_size
from Modules.patients_page import PatientsPage
from Modules.doctors_page import DoctorsPage
from Modules.appointments_page import AppointmentsPage
from Modules.resources_page import ResourcesPage
from Modules.billings_page import BillingsPage



class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(" 🏥Hospital Management System")

        self.resize(1200, 700)
        self.init_ui()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        # Title
        title = QLabel("🏥 Hospital Management System")
        title.setAlignment(Qt.AlignCenter)
        font = QFont("Arial", 22, QFont.Bold)
        title.setFont(font)
        layout.addWidget(title)

        # Stack for pages
        self.stacked_widget = QStackedWidget()

        self.patients_page = PatientsPage()
        self.doctors_page = DoctorsPage()
        self.appointments_page = AppointmentsPage()
        self.resources_page = ResourcesPage()
        self.billings_page = BillingsPage()

        self.stacked_widget.addWidget(self.patients_page)      # index 0
        self.stacked_widget.addWidget(self.doctors_page)       # index 1
        self.stacked_widget.addWidget(self.appointments_page)  # index 2
        self.stacked_widget.addWidget(self.resources_page) # index 3
        self.stacked_widget.addWidget(self.billings_page)    # index 4

        layout.addWidget(self.stacked_widget)

        # Navigation Buttons
        btn_layout = QHBoxLayout()
        btn_patients = QPushButton("Patients")
        btn_doctors = QPushButton("Doctors")
        btn_appointments = QPushButton("Appointments")
        btn_resources = QPushButton("Resources")
        btn_billings = QPushButton("Billings")

        buttons = [btn_patients, btn_doctors, btn_appointments, btn_resources,btn_billings]
        for btn in buttons:
            btn.setMinimumHeight(50)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: blue;
                    color: white;
                    border-radius: 10px;
                    font-size:12px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: green;
                }
            """)
            btn_layout.addWidget(btn)

        layout.addLayout(btn_layout)

        # Button connections
        btn_patients.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(0))
        btn_doctors.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(1))
        btn_appointments.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(2))
        btn_resources.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(3))
        btn_billings.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(4))

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
