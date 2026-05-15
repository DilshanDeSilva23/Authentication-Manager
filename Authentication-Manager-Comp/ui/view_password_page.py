from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QFormLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox, 
    QProgressBar, QFrame, QApplication, QDialog, QMenu
)
from PySide6.QtCore import Qt, QTimer, QSize
from PySide6.QtGui import QIcon, QFont, QColor, QPalette, QClipboard, QAction

import re
import os

from ui.common_styles import StyledLabel, StyledButton, create_section_header, create_danger_zone


class IconButton(QPushButton):
    def __init__(self, icon_path, tooltip="", parent=None, size=24):
        super().__init__(parent)
        
        self.setToolTip(tooltip)
        
        
        self.setIcon(QIcon(icon_path))
        
        
        self.setIconSize(QSize(size - 4, size - 4))
        
        
        button_size = size + 24
        self.setFixedWidth(button_size)
        self.setFixedHeight(button_size)
        
        
        
        self.setStyleSheet("""
            QPushButton {
                background-color: #343a40;
                border: none;
                border-radius: 10px;
                padding: 6px;
                margin: 2px;
            }
            QPushButton:hover {
                background-color: #495057;
            }
            QPushButton:pressed {
                background-color: #212529;
            }
        """)
        
        
        self.setProperty("class", "icon-btn")
        
    def sizeHint(self):
        
        return QSize(self.width(), self.height())


class EditPasswordDialog(QDialog):
    def __init__(self, parent=None, current_data=None):
        super().__init__(parent)
        self.setWindowTitle("Edit Password")
        self.setMinimumWidth(350)
        self.resize(400, 300)
        
        self.current_data = current_data
        
        
        self.setStyleSheet("""
            QDialog {
                background-color: #f8f9fa;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        
        title = StyledLabel("Edit Password", "title")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        layout.addWidget(title)
        
        
        name_label = StyledLabel("Name:", "info")
        layout.addWidget(name_label)
        
        self.name_input = QLineEdit(self)
        self.name_input.setPlaceholderText("Password name")
        self.name_input.setText(current_data[1] if current_data and len(current_data) > 1 else "")
        self.name_input.setMinimumHeight(35)
        layout.addWidget(self.name_input)
        
        
        username_label = StyledLabel("Username/Email:", "info")
        layout.addWidget(username_label)
        
        self.username_input = QLineEdit(self)
        self.username_input.setPlaceholderText("Username or email address")
        self.username_input.setText(current_data[2] if current_data and len(current_data) > 2 else "")
        self.username_input.setMinimumHeight(35)
        
        self.username_input.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.username_input.customContextMenuRequested.connect(self.username_context_menu)
        layout.addWidget(self.username_input)
        
        
        password_label = StyledLabel("Password:", "info")
        layout.addWidget(password_label)
        
        password_container = QWidget()
        password_layout = QHBoxLayout(password_container)
        password_layout.setContentsMargins(0, 0, 0, 0)
        password_layout.setSpacing(10)
        
        self.password_input = QLineEdit(self)
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setText(current_data[3] if current_data and len(current_data) > 3 else "")
        self.password_input.setMinimumHeight(35)
        
        self.password_input.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.password_input.customContextMenuRequested.connect(self.password_context_menu)
        password_layout.addWidget(self.password_input)
        
        
        self.toggle_password_btn = IconButton(
            os.path.join(os.path.dirname(__file__), "resources/eye.png"),
            "Show password",
            size=20
        )
        self.toggle_password_btn.clicked.connect(self.toggle_password_visibility)
        password_layout.addWidget(self.toggle_password_btn)
        
        layout.addWidget(password_container)
        
        
        url_label = StyledLabel("URL:", "info")
        layout.addWidget(url_label)
        
        self.url_input = QLineEdit(self)
        self.url_input.setPlaceholderText("Website URL (optional)")
        self.url_input.setText(current_data[4] if current_data and len(current_data) > 4 else "")
        self.url_input.setMinimumHeight(35)
        
        self.url_input.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.url_input.customContextMenuRequested.connect(self.url_context_menu)
        layout.addWidget(self.url_input)
        
        
        layout.addStretch(1)
        
        
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        cancel_btn = StyledButton("Cancel", "secondary")
        cancel_btn.setMinimumHeight(35)
        cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(cancel_btn)
        
        save_btn = StyledButton("Save")
        save_btn.setMinimumHeight(35)
        save_btn.clicked.connect(self.accept)
        button_layout.addWidget(save_btn)
        
        layout.addLayout(button_layout)
        
    def username_context_menu(self, position):
        
        menu = QMenu()
        
        
        if self.username_input.text():
            copy_action = QAction("Copy", self)
            copy_action.triggered.connect(lambda: self.copy_to_clipboard(self.username_input.text()))
            menu.addAction(copy_action)
            
            
            menu.addSeparator()
        
        clear_action = QAction("Clear", self)
        clear_action.triggered.connect(self.username_input.clear)
        menu.addAction(clear_action)
        
        menu.exec(self.username_input.mapToGlobal(position))
    
    def password_context_menu(self, position):
        
        menu = QMenu()
        
        
        if self.password_input.text():
            copy_action = QAction("Copy", self)
            copy_action.triggered.connect(lambda: self.copy_to_clipboard(self.password_input.text()))
            menu.addAction(copy_action)
            
            
            if self.password_input.echoMode() == QLineEdit.EchoMode.Password:
                show_action = QAction("Show", self)
                show_action.triggered.connect(lambda: self.set_password_visible(True))
                menu.addAction(show_action)
            else:
                hide_action = QAction("Hide", self)
                hide_action.triggered.connect(lambda: self.set_password_visible(False))
                menu.addAction(hide_action)
            
            
            menu.addSeparator()
        
        clear_action = QAction("Clear", self)
        clear_action.triggered.connect(self.password_input.clear)
        menu.addAction(clear_action)
        
        
        generate_action = QAction("Generate Strong Password", self)
        generate_action.triggered.connect(self.generate_password)
        menu.addAction(generate_action)
        
        menu.exec(self.password_input.mapToGlobal(position))
    
    def url_context_menu(self, position):
        
        menu = QMenu()
        
        
        if self.url_input.text():
            copy_action = QAction("Copy", self)
            copy_action.triggered.connect(lambda: self.copy_to_clipboard(self.url_input.text()))
            menu.addAction(copy_action)
            
            
            menu.addSeparator()
        
        clear_action = QAction("Clear", self)
        clear_action.triggered.connect(self.url_input.clear)
        menu.addAction(clear_action)
        
        menu.exec(self.url_input.mapToGlobal(position))
    
    def copy_to_clipboard(self, text):
        
        clipboard = QApplication.clipboard()
        clipboard.setText(text)
        QMessageBox.information(self, "Copied", "Copied to clipboard")
    
    def set_password_visible(self, visible):
        
        if visible:
            self.password_input.setEchoMode(QLineEdit.EchoMode.Normal)
            self.toggle_password_btn.setIcon(QIcon(os.path.join(os.path.dirname(__file__), "resources/eye-no.png")))
            self.toggle_password_btn.setToolTip("Hide password")
        else:
            self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
            self.toggle_password_btn.setIcon(QIcon(os.path.join(os.path.dirname(__file__), "resources/eye.png")))
            self.toggle_password_btn.setToolTip("Show password")
    
    def generate_password(self):
        
        import random
        import string
        
        
        chars = string.ascii_letters + string.digits + string.punctuation
        password = ''.join(random.choice(chars) for _ in range(16))
        
        self.password_input.setText(password)
        
        self.set_password_visible(True)
        
    def toggle_password_visibility(self):
        
        if self.password_input.echoMode() == QLineEdit.EchoMode.Password:
            self.set_password_visible(True)
        else:
            self.set_password_visible(False)
    
    def get_data(self):
        return {
            "name": self.name_input.text(),
            "username": self.username_input.text(),
            "password": self.password_input.text(),
            "url": self.url_input.text()
        }

class ViewPasswordPage(QWidget):
    def __init__(self, page_signal, pm):
        """
        page_signal: Signal(int) for navigation (same as other pages)
        pm: the shared PasswordManager instance
        """
        super().__init__()
        self.page_signal = page_signal
        self.pm = pm
        self.password_id = None
        self.is_editing = False

        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(30, 20, 30, 30)
        self.layout.setSpacing(20)  

        self.title = StyledLabel("Password Details", "title")
        self.title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        self.layout.addWidget(self.title)
        
        
        spacer = QWidget()
        spacer.setFixedHeight(10)
        self.layout.addWidget(spacer)

        
        name_container = QWidget()
        name_container.setFixedWidth(350)  
        name_header = QHBoxLayout(name_container)
        name_header.setContentsMargins(0, 0, 0, 0)
        name_header.setSpacing(10)
        
        self.name_label = StyledLabel("", "subtitle")
        self.name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        name_header.addWidget(self.name_label, 1)
        
        
        edit_btn = IconButton(
            os.path.join(os.path.dirname(__file__), "resources/edit.png"),
            "Edit password entry",
            size=20
        )
        edit_btn.clicked.connect(self.edit_password)
        name_header.addWidget(edit_btn)
        
        
        name_container_layout = QHBoxLayout()
        name_container_layout.addStretch(1)
        name_container_layout.addWidget(name_container)
        name_container_layout.addStretch(1)
        
        
        self.layout.addLayout(name_container_layout)

        
        icon_size = 20

        self.details_section = create_section_header("Details")
        self.details_layout = self.details_section.layout()

        username_container = QWidget()
        username_layout = QHBoxLayout()
        username_container.setLayout(username_layout)
        username_layout.setContentsMargins(0, 0, 0, 0)
        username_layout.setSpacing(10)
        
        username_label = StyledLabel("Username/Email:", "info")
        username_label.setStyleSheet("font-weight: 600; color: #7b2cbf; background-color: transparent;")
        username_layout.addWidget(username_label)
        
        self.username_value = StyledLabel("")
        self.username_value.setStyleSheet("color: #212529; background-color: transparent;")
        username_layout.addWidget(self.username_value, 1)
        
        
        copy_username_btn = IconButton(
            os.path.join(os.path.dirname(__file__), "resources/copy.png"),
            "Copy username to clipboard",
            size=icon_size
        )
        copy_username_btn.clicked.connect(lambda: self.copy_to_clipboard(self.username_value.text()))
        username_layout.addWidget(copy_username_btn)
        
        self.details_layout.addWidget(username_container)

        password_container = QWidget()
        password_layout = QHBoxLayout()
        password_container.setLayout(password_layout)
        password_layout.setContentsMargins(0, 0, 0, 0)
        password_layout.setSpacing(10)
        
        password_label = StyledLabel("Password:", "info")
        password_label.setStyleSheet("font-weight: 600; color: #7b2cbf; background-color: transparent;")
        password_layout.addWidget(password_label)
        
        self.password_value = StyledLabel("")
        self.password_value.setStyleSheet("color: #212529; background-color: transparent;")
        self.password_value.setTextFormat(Qt.TextFormat.PlainText)
        password_layout.addWidget(self.password_value, 1)
        
        
        self.toggle_btn = IconButton(
            os.path.join(os.path.dirname(__file__), "resources/eye.png"),
            "Show password",
            size=icon_size
        )
        self.toggle_btn.clicked.connect(self.toggle_password_visibility)
        password_layout.addWidget(self.toggle_btn)
        
        
        copy_password_btn = IconButton(
            os.path.join(os.path.dirname(__file__), "resources/copy.png"),
            "Copy password to clipboard",
            size=icon_size
        )
        copy_password_btn.clicked.connect(lambda: self.copy_to_clipboard(self.password_value.text()))
        password_layout.addWidget(copy_password_btn)
        
        self.details_layout.addWidget(password_container)

        url_container = QWidget()
        url_layout = QHBoxLayout()
        url_container.setLayout(url_layout)
        url_layout.setContentsMargins(0, 0, 0, 0)
        url_layout.setSpacing(10)
        
        url_label = StyledLabel("URL:", "info")
        url_label.setStyleSheet("font-weight: 600; color: #7b2cbf; background-color: transparent;")
        url_layout.addWidget(url_label)
        
        self.url_value = StyledLabel("")
        self.url_value.setStyleSheet("color: #212529; background-color: transparent;")
        url_layout.addWidget(self.url_value, 1)
        
        
        copy_url_btn = IconButton(
            os.path.join(os.path.dirname(__file__), "resources/copy.png"),
            "Copy URL to clipboard",
            size=icon_size
        )
        copy_url_btn.clicked.connect(lambda: self.copy_to_clipboard(self.url_value.text()))
        url_layout.addWidget(copy_url_btn)
        
        self.details_layout.addWidget(url_container)
        
        self.layout.addWidget(self.details_section)

        self.copy_feedback = StyledLabel("", "success")
        self.copy_feedback.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        self.layout.addWidget(self.copy_feedback)

        

        buttons_layout = QHBoxLayout()
        buttons_layout.setContentsMargins(0, 10, 0, 0)
        
        back_btn = StyledButton("Back", "secondary")
        back_btn.clicked.connect(lambda: self.page_signal.emit(3))
        buttons_layout.addWidget(back_btn)
        
        self.layout.addLayout(buttons_layout)

        self.layout.addStretch(1)

        self.danger_zone = create_danger_zone(
            "Danger Zone",
            "Delete this password permanently.",
            "Delete Password",
            self.on_delete
        )
        self.layout.addWidget(self.danger_zone)

        self.real_password = ""
        
    def set_password_id(self, password_id):
        
        self.password_id = password_id
        self.load_password_data()
        
    def load_password_data(self):
        
        if not self.password_id:
            return
            
        password = self.pm.get_password(self.password_id)
        if not password:
            return
            
        
        _id, name, username, pwd, url = password
        
        self.name_label.setText(name)
        self.username_value.setText(username or "")
        self.real_password = pwd or ""
        self.password_value.setText("••••••••••••••")
        self.url_value.setText(url or "")
        
    def toggle_password_visibility(self):
        
        if self.password_value.text() == "••••••••••••••":
            self.password_value.setText(self.real_password)
            self.toggle_btn.setIcon(QIcon(os.path.join(os.path.dirname(__file__), "resources/eye-no.png")))
            self.toggle_btn.setToolTip("Hide password")
        else:
            self.password_value.setText("••••••••••••••")
            self.toggle_btn.setIcon(QIcon(os.path.join(os.path.dirname(__file__), "resources/eye.png")))
            self.toggle_btn.setToolTip("Show password")
            
    def copy_to_clipboard(self, text):
        
        if not text:
            return
            
        clipboard = QApplication.clipboard()
        clipboard.setText(text)
        
        self.copy_feedback.setText("Copied to clipboard!")
        QTimer.singleShot(2000, lambda: self.copy_feedback.setText(""))

    def edit_password(self):
        
        if not self.password_id:
            return
            
        password = self.pm.get_password(self.password_id)
        if not password:
            return
            
        dialog = EditPasswordDialog(self, password)
        if dialog.exec():
            data = dialog.get_data()
            try:
                self.pm.update_password(
                    self.password_id,
                    data["name"],
                    data["username"],
                    data["password"],
                    data["url"]
                )
                QMessageBox.information(self, "Success", "Password entry updated successfully")
                self.load_password_data()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to update password entry: {str(e)}")

    def on_delete(self):
        
        if not self.password_id:
            return
            
        result = QMessageBox.question(
            self,
            "Delete Password",
            "Are you sure you want to delete this password?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        
        if result == QMessageBox.StandardButton.Yes:
            self.pm.delete_password(self.password_id)
            self.page_signal.emit(3)
        
    def refresh(self):
        
        self.load_password_data()

    def showEvent(self, event):
        
        super().showEvent(event)
