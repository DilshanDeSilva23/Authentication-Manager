from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QLineEdit, QMessageBox
)
from PySide6.QtCore import Qt

from ui.common_styles import StyledLabel, StyledButton, PasswordValidationWidget

class ForgotPasswordPage(QWidget):
    def __init__(self, page_signal, pm):
        super().__init__()
        self.page_signal = page_signal
        self.pm = pm

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 20, 30, 30)
        layout.setSpacing(10)
        layout.addStretch(1)

        title = StyledLabel("Forgot Password", "title")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        layout.addWidget(title)

        subtitle = StyledLabel(
            "Answer your security questions to reset your vault password. "
            "Note: your existing vault data will be lost.",
            "info"
        )
        subtitle.setWordWrap(True)
        subtitle.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        layout.addWidget(subtitle)

        self.no_sq_warn = StyledLabel(
            "No security questions were set up for this vault. "
            "Password recovery is not possible. You must remember your password.",
            "error"
        )
        self.no_sq_warn.setWordWrap(True)
        self.no_sq_warn.hide()
        layout.addWidget(self.no_sq_warn)

        self.q1_label = StyledLabel("", "info")
        self.q1_label.setStyleSheet("font-weight: 600; font-size: 13px; color: #343a40; background-color: transparent; margin-top: 8px;")
        layout.addWidget(self.q1_label)

        self.a1_ipt = QLineEdit()
        self.a1_ipt.setPlaceholderText("Answer")
        layout.addWidget(self.a1_ipt)

        self.q2_label = StyledLabel("", "info")
        self.q2_label.setStyleSheet("font-weight: 600; font-size: 13px; color: #343a40; background-color: transparent; margin-top: 8px;")
        layout.addWidget(self.q2_label)

        self.a2_ipt = QLineEdit()
        self.a2_ipt.setPlaceholderText("Answer")
        layout.addWidget(self.a2_ipt)

        self.verify_btn = StyledButton("Verify Answers")
        self.verify_btn.clicked.connect(self.verify_answers)
        layout.addWidget(self.verify_btn)

        self.err_label = StyledLabel("", "error")
        layout.addWidget(self.err_label)

        self.new_pw_label = StyledLabel("New Password", "info")
        self.new_pw_label.setStyleSheet("font-weight: 600; font-size: 13px; color: #343a40; background-color: transparent; margin-top: 8px;")
        self.new_pw_label.hide()
        layout.addWidget(self.new_pw_label)

        self.new_pw_ipt = QLineEdit()
        self.new_pw_ipt.setPlaceholderText("New Password")
        self.new_pw_ipt.setEchoMode(QLineEdit.EchoMode.Password)
        self.new_pw_ipt.textChanged.connect(self._on_password_changed)
        self.new_pw_ipt.hide()
        layout.addWidget(self.new_pw_ipt)

        self.pw_validation = PasswordValidationWidget()
        self.pw_validation.hide()
        layout.addWidget(self.pw_validation)

        self.confirm_pw_ipt = QLineEdit()
        self.confirm_pw_ipt.setPlaceholderText("Confirm New Password")
        self.confirm_pw_ipt.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_pw_ipt.textChanged.connect(self._on_password_changed)
        self.confirm_pw_ipt.hide()
        layout.addWidget(self.confirm_pw_ipt)

        self.reset_btn = StyledButton("Reset Password")
        self.reset_btn.clicked.connect(self.reset_password)
        self.reset_btn.setEnabled(False)
        self.reset_btn.setStyleSheet("""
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
        self.reset_btn.hide()
        layout.addWidget(self.reset_btn)

        back_btn = StyledButton("Back to Login")
        back_btn.clicked.connect(lambda: self.page_signal.emit(1))
        layout.addWidget(back_btn)

        layout.addStretch(1)

    def _on_password_changed(self):
        pw = self.new_pw_ipt.text()
        cpw = self.confirm_pw_ipt.text()
        self.pw_validation.update_criteria(pw)
        passwords_match = pw == cpw and pw != ""
        all_strength = self.pw_validation.all_criteria_met(pw)
        self.reset_btn.setEnabled(all_strength and passwords_match)

    def refresh(self):
        self._reset_state()
        if not self.pm.has_security_questions():
            self.no_sq_warn.show()
            self.q1_label.hide()
            self.a1_ipt.hide()
            self.q2_label.hide()
            self.a2_ipt.hide()
            self.verify_btn.hide()
            return
        self.no_sq_warn.hide()
        self.q1_label.show()
        self.a1_ipt.show()
        self.q2_label.show()
        self.a2_ipt.show()
        self.verify_btn.show()
        q1, q2 = self.pm.get_security_questions()
        self.q1_label.setText(q1 or "Question 1")
        self.q2_label.setText(q2 or "Question 2")

    def _reset_state(self):
        self.a1_ipt.clear()
        self.a2_ipt.clear()
        self.new_pw_ipt.clear()
        self.confirm_pw_ipt.clear()
        self.err_label.setText("")
        self.new_pw_label.hide()
        self.new_pw_ipt.hide()
        self.pw_validation.hide()
        self.pw_validation.update_criteria("")
        self.confirm_pw_ipt.hide()
        self.reset_btn.hide()
        self.reset_btn.setEnabled(False)
        self.verify_btn.show()
        self.a1_ipt.setEnabled(True)
        self.a2_ipt.setEnabled(True)

    def verify_answers(self):
        if not self.a1_ipt.text().strip() or not self.a2_ipt.text().strip():
            self.err_label.setText("Please answer both questions.")
            return

        if self.pm.verify_security_answers(self.a1_ipt.text(), self.a2_ipt.text()):
            self.err_label.setText("")
            self.verify_btn.hide()
            self.a1_ipt.setEnabled(False)
            self.a2_ipt.setEnabled(False)
            self.new_pw_label.show()
            self.new_pw_ipt.show()
            self.pw_validation.show()
            self.confirm_pw_ipt.show()
            self.reset_btn.show()
        else:
            self.err_label.setText("Incorrect answers. Please try again.")

    def reset_password(self):
        new_pw = self.new_pw_ipt.text()
        confirm_pw = self.confirm_pw_ipt.text()

        if not self.pw_validation.all_criteria_met(new_pw):
            self.err_label.setText("Password does not meet all requirements.")
            return

        if new_pw != confirm_pw:
            self.err_label.setText("Passwords do not match.")
            return

        reply = QMessageBox.question(
            self,
            "Confirm Reset",
            "This will permanently delete your existing vault and all stored credentials.\n\nAre you sure?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            if self.pm.reset_vault(new_pw):
                QMessageBox.information(self, "Success", "Your vault has been reset with the new password.")
                self.page_signal.emit(2)
            else:
                self.err_label.setText("Failed to reset vault. Please try again.")