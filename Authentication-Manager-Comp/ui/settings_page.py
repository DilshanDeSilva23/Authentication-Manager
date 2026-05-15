from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout,
    QFrame, QLineEdit, QMessageBox
)
from PySide6.QtCore import Qt

from ui.common_styles import StyledLabel, StyledButton, create_section_header, create_danger_zone, PasswordValidationWidget

class SettingsPage(QWidget):
    def __init__(self, page_signal, pm):
        super().__init__()
        self.pm = pm
        self.page_signal = page_signal

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 20, 30, 30)
        layout.setSpacing(20)

        
        title = StyledLabel("Settings", "title")
        title.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(title)

        
        content_container = QWidget()
        content_layout = QVBoxLayout(content_container)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(30)  

        
        password_section = create_section_header("Change Password")
        password_layout = password_section.layout()
        password_layout.setSpacing(15)

        self.current_password = QLineEdit()
        self.current_password.setPlaceholderText("Current Password")
        self.current_password.setEchoMode(QLineEdit.Password)
        self.current_password.setMinimumHeight(35)  
        password_layout.addWidget(self.current_password)

        self.new_password = QLineEdit()
        self.new_password.setPlaceholderText("New Password")
        self.new_password.setEchoMode(QLineEdit.Password)
        self.new_password.setMinimumHeight(35)
        self.new_password.textChanged.connect(self._on_new_password_changed)
        password_layout.addWidget(self.new_password)

        self.pw_validation = PasswordValidationWidget()
        password_layout.addWidget(self.pw_validation)

        self.confirm_password = QLineEdit()
        self.confirm_password.setPlaceholderText("Confirm New Password")
        self.confirm_password.setEchoMode(QLineEdit.Password)
        self.confirm_password.setMinimumHeight(35)
        self.confirm_password.textChanged.connect(self._on_new_password_changed)
        password_layout.addWidget(self.confirm_password)

        self.change_password_btn = StyledButton("Change Password")
        self.change_password_btn.setMinimumHeight(35)
        self.change_password_btn.setEnabled(False)
        self.change_password_btn.setStyleSheet("""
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
        self.change_password_btn.clicked.connect(self._change_password)
        password_layout.addWidget(self.change_password_btn)

        content_layout.addWidget(password_section)

        
        delete_section = create_danger_zone(
            "Delete Vault",
            "Permanently delete your vault and all stored credentials.",
            "Delete Vault",
            self.delete_vault
        )
        content_layout.addWidget(delete_section)

        layout.addWidget(content_container)

        
        layout.addStretch(1)

        
        back_btn = StyledButton("Back")
        back_btn.clicked.connect(lambda: page_signal.emit(2))  
        back_btn.setMinimumHeight(35)  
        back_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #495057, stop:1 #343a40);
                color: white;
                margin-top: 10px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #6c757d, stop:1 #495057);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #212529, stop:1 #343a40);
            }
        """)
        layout.addWidget(back_btn)

    def _on_new_password_changed(self):
        pw = self.new_password.text()
        cpw = self.confirm_password.text()
        self.pw_validation.update_criteria(pw)
        passwords_match = pw == cpw and pw != ""
        all_strength = self.pw_validation.all_criteria_met(pw)
        self.change_password_btn.setEnabled(all_strength and passwords_match and bool(self.current_password.text()))

    def _change_password(self):
        current_pw = self.current_password.text()
        new_pw = self.new_password.text()
        confirm_pw = self.confirm_password.text()
        
        if not current_pw or not new_pw or not confirm_pw:
            QMessageBox.warning(self, "Error", "Please fill in all password fields.")
            return

        if not self.pw_validation.all_criteria_met(new_pw):
            QMessageBox.warning(self, "Error", "New password does not meet all requirements.")
            return

        if new_pw != confirm_pw:
            QMessageBox.warning(self, "Error", "New passwords do not match.")
            return

        success = self.pm.change_password(current_pw, new_pw)
        if success:
            QMessageBox.information(self, "Success", "Password changed successfully!")
            for widget in self.findChildren(QLineEdit):
                widget.clear()
            self.pw_validation.update_criteria("")
            self.change_password_btn.setEnabled(False)
            self.page_signal.emit(2)
        else:
            QMessageBox.warning(self, "Error", "Current password is incorrect.")

    def delete_vault(self):
        
        result = QMessageBox.question(
            self,
            "Delete Vault",
            "Are you sure you want to delete your vault?\n\nThis action cannot be undone and all your stored credentials will be lost.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if result == QMessageBox.StandardButton.Yes:
            self.pm.delete_vault()
            self.page_signal.emit(0)