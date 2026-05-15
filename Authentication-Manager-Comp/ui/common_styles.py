import re
from PySide6.QtWidgets import (
    QLabel, QPushButton, QFrame, QWidget, QVBoxLayout, QHBoxLayout, 
    QSizePolicy, QSpacerItem
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QFont

class StyledCard(QFrame):
    
    def __init__(self, parent=None, background_color="#ffffff", hover_effect=False):
        super().__init__(parent)
        self.setProperty("class", "card")
        self.setStyleSheet(f"background-color: {background_color};")
        
        if hover_effect:
            self.setCursor(Qt.CursorShape.PointingHandCursor)
    
    def set_layout(self, layout):
        
        layout.setContentsMargins(15, 12, 15, 12)
        layout.setSpacing(5)
        self.setLayout(layout)

class StyledLabel(QLabel):
    
    def __init__(self, text="", label_type="default", parent=None):
        super().__init__(text, parent)
        
        self.setProperty("class", label_type)
        

        if label_type == "title":
            self.setStyleSheet("font-size: 22pt; font-weight: 700; color: #343a40; background-color: transparent;")
        elif label_type == "subtitle":
            self.setStyleSheet("font-size: 16pt; font-weight: 600; color: #495057; background-color: transparent;")
        elif label_type == "info":
            self.setStyleSheet("font-weight: 500; color: #7b2cbf; background-color: transparent;")
        elif label_type == "error":
            self.setStyleSheet("font-weight: 500; color: #e5383b; background-color: transparent;")
        elif label_type == "success":
            self.setStyleSheet("font-weight: 500; color: #40916c; background-color: transparent;")
        else:
            self.setStyleSheet("color: #495057; background-color: transparent;")

class StyledButton(QPushButton):
    
    def __init__(self, text="", button_type="primary", parent=None):
        super().__init__(text, parent)
        
        self.setProperty("class", button_type)
        

        self.setMinimumHeight(30)
        

        if button_type == "danger":
            self.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #e5383b, stop:1 #ba181b);
                    color: white;
                    border: none;
                    padding: 6px 14px;
                    border-radius: 4px;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #f25c54, stop:1 #d90429);
                }
                QPushButton:pressed {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #a4161a, stop:1 #660708);
                }
            """)
        elif button_type == "secondary":
            self.setStyleSheet("""
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #6c757d, stop:1 #495057);
                    color: white;
                    border: none;
                    padding: 6px 14px;
                    border-radius: 4px;
                    font-weight: 600;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #5c636a, stop:1 #343a40);
                }
                QPushButton:pressed {
                    background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                        stop:0 #343a40, stop:1 #212529);
                }
            """)


def create_section_header(title, subtitle=None):
    
    container = QWidget()
    layout = QVBoxLayout(container)
    layout.setContentsMargins(0, 0, 0, 5)
    layout.setSpacing(4)
    
    title_label = StyledLabel(title, "info")
    title_label.setStyleSheet("font-weight: 600; font-size: 16px; color: #343a40; background-color: transparent;")
    layout.addWidget(title_label)
    
    if subtitle:
        subtitle_label = StyledLabel(subtitle)
        subtitle_label.setWordWrap(True)
        layout.addWidget(subtitle_label)
    
    return container

def create_danger_zone(title, description, button_text, on_click_function):
    
    danger_zone = StyledCard(background_color="#ffebee")
    danger_layout = QVBoxLayout()
    danger_layout.setContentsMargins(15, 8, 15, 8)
    danger_layout.setSpacing(3)
    danger_zone.set_layout(danger_layout)
    
    danger_label = StyledLabel(title, "error")
    danger_label.setStyleSheet("font-weight: 600; font-size: 16px; color: #e5383b; background-color: transparent;")
    danger_layout.addWidget(danger_label)
    
    danger_desc = StyledLabel(description)
    danger_desc.setWordWrap(True)
    danger_desc.setStyleSheet("color: #343a40; background-color: transparent;")
    danger_layout.addWidget(danger_desc)
    
    delete_btn = StyledButton(button_text, "danger")
    danger_layout.addWidget(delete_btn)
    

    delete_btn.clicked.connect(on_click_function)
    
    return danger_zone

class PasswordValidator:
    CRITERIA = [
        ("At least 8 characters", lambda pw: len(pw) >= 8),
        ("An uppercase letter", lambda pw: bool(re.search(r'[A-Z]', pw))),
        ("A lowercase letter", lambda pw: bool(re.search(r'[a-z]', pw))),
        ("A digit", lambda pw: bool(re.search(r'\d', pw))),
        ("A special character", lambda pw: bool(re.search(r'[!@#$%^&*()_+\-=\[\]{};\'\\:"|<>,./?`~]', pw))),
    ]

    @classmethod
    def validate(cls, password):
        return [(desc, check(password)) for desc, check in cls.CRITERIA]

    @classmethod
    def all_met(cls, password):
        return all(check(password) for _, check in cls.CRITERIA)


class PasswordValidationWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 4, 0, 4)
        layout.setSpacing(2)

        self._labels = []
        for desc, _ in PasswordValidator.CRITERIA:
            label = QLabel(f"✗  {desc}")
            label.setStyleSheet("font-size: 11px; color: #e5383b; background-color: transparent; padding: 1px 0;")
            layout.addWidget(label)
            self._labels.append(label)

    def update_criteria(self, password):
        results = PasswordValidator.validate(password)
        for label, (desc, is_met) in zip(self._labels, results):
            if is_met:
                label.setText(f"✓  {desc}")
                label.setStyleSheet("font-size: 11px; color: #52b788; background-color: transparent; padding: 1px 0;")
            else:
                label.setText(f"✗  {desc}")
                label.setStyleSheet("font-size: 11px; color: #e5383b; background-color: transparent; padding: 1px 0;")

    def all_criteria_met(self, password):
        return PasswordValidator.all_met(password)


def add_form_row(layout, label_text, widget, info_text=None):
    
    row_layout = QVBoxLayout()
    row_layout.setContentsMargins(0, 0, 0, 0)
    row_layout.setSpacing(3)
    
    label = StyledLabel(label_text)
    label.setStyleSheet("font-weight: 500; color: #495057; background-color: transparent;")
    row_layout.addWidget(label)
    
    row_layout.addWidget(widget)
    
    if info_text:
        info = StyledLabel(info_text, "info")
        info.setStyleSheet("font-size: 9pt; color: #6c757d; background-color: transparent;")
        row_layout.addWidget(info)
    
    layout.addLayout(row_layout)
    
    return row_layout 