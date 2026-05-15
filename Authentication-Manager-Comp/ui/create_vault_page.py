from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit, QHBoxLayout
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt

from ui.common_styles import StyledLabel, StyledButton, PasswordValidationWidget

class CreateVaultPage(QWidget):
    def __init__(self, page_signal, password_signal, pm):
        super().__init__()
        self.page_signal = page_signal
        self.password_signal = password_signal
        self.pm = pm

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 20, 30, 30)
        layout.setSpacing(10)

        layout.addStretch(1)

        title = StyledLabel("Create Vault", "title")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        title.setMinimumHeight(40)
        layout.addWidget(title)

        img_container = QWidget()
        img_layout = QHBoxLayout(img_container)
        img_layout.setContentsMargins(0, 0, 0, 0)
        img_layout.setSpacing(0)

        img = QLabel()
        pixmap = QPixmap("ui/resources/logo.png")

        scaled_pixmap = pixmap.scaled(200, 200, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        img.setPixmap(scaled_pixmap)
        img.setAlignment(Qt.AlignmentFlag.AlignCenter)
        img_layout.addWidget(img)

        layout.addWidget(img_container)

        self.pw_ipt = QLineEdit()
        self.pw_ipt.setPlaceholderText("Password")
        self.pw_ipt.setEchoMode(QLineEdit.EchoMode.Password)
        self.pw_ipt.textChanged.connect(self._on_password_changed)
        layout.addWidget(self.pw_ipt)

        self.pw_validation = PasswordValidationWidget()
        layout.addWidget(self.pw_validation)

        self.cpw_ipt = QLineEdit()
        self.cpw_ipt.setPlaceholderText("Confirm password")
        self.cpw_ipt.setEchoMode(QLineEdit.EchoMode.Password)
        self.cpw_ipt.textChanged.connect(self._on_password_changed)
        layout.addWidget(self.cpw_ipt)

        self.err_label = StyledLabel("", "error")
        layout.addWidget(self.err_label)

        self.btn = StyledButton("Continue")
        self.btn.setEnabled(False)
        self.btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #9d4edd, stop:1 #7b2cbf);
                color: white;
                border: none;
                padding: 6px 14px;
                border-radius: 4px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #c77dff, stop:1 #9d4edd);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #5a189a, stop:1 #7b2cbf);
            }
            QPushButton:disabled {
                background: #adb5bd;
                color: #dee2e6;
            }
        """)
        self.btn.clicked.connect(self.on_continue)
        layout.addWidget(self.btn)

        layout.addStretch(1)

    def _on_password_changed(self):
        pw = self.pw_ipt.text()
        cpw = self.cpw_ipt.text()
        self.pw_validation.update_criteria(pw)
        passwords_match = pw == cpw and pw != ""
        all_strength = self.pw_validation.all_criteria_met(pw)
        self.btn.setEnabled(all_strength and passwords_match)

    def on_continue(self):
        pw = self.pw_ipt.text()
        cpw = self.cpw_ipt.text()

        if not self.pw_validation.all_criteria_met(pw):
            self.err_label.setText("Password does not meet all requirements.")
            return
        if pw != cpw:
            self.err_label.setText("Passwords do not match.")
            return

        self.err_label.setText("")
        self.pm.set_temp_password(pw)
        self.page_signal.emit(11)