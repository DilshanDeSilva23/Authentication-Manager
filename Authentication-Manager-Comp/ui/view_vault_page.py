from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, 
    QFrame, QGridLayout, QSpacerItem, QSizePolicy
)
from PySide6.QtGui import QPixmap, QIcon, QFont
from PySide6.QtCore import Qt, QSize
import os

from ui.common_styles import StyledCard, StyledLabel, StyledButton, create_section_header, create_danger_zone

class VaultCard(StyledCard):
    def __init__(self, title, count, icon_text, on_click=None, parent=None):
        super().__init__(parent, hover_effect=True)
        self.setMinimumHeight(80)
        

        layout = QVBoxLayout()
        self.set_layout(layout)
        

        top_layout = QHBoxLayout()
        top_layout.setContentsMargins(0, 0, 0, 0)
        top_layout.setSpacing(15)
        

        icon_label = QLabel(icon_text)
        icon_label.setStyleSheet("font-size: 32px; color: #7b2cbf; background-color: transparent;")
        top_layout.addWidget(icon_label)
        
        top_layout.addStretch(1)
        

        count_label = QLabel(str(count))
        count_label.setStyleSheet("font-size: 22px; font-weight: bold; color: #212529; background-color: transparent;")
        top_layout.addWidget(count_label)
        
        layout.addLayout(top_layout)
        

        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setFrameShadow(QFrame.Sunken)
        separator.setFixedHeight(1)
        separator.setStyleSheet("background-color: #dee2e6;")
        layout.addWidget(separator)
        

        title_label = StyledLabel(title, "info")
        title_label.setStyleSheet("font-size: 15px; font-weight: 600; color: #7b2cbf; background-color: transparent;")
        layout.addWidget(title_label)
        

        if on_click:
            self.mousePressEvent = lambda event: on_click()

class ViewVaultPage(QWidget):
    def __init__(self, page_signal, pm):
        super().__init__()
        self.pm = pm
        self.page_signal = page_signal

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 20, 30, 30)
        layout.setSpacing(10)


        
        header = QWidget()
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(0)
        
        title_container = QWidget()
        title_layout = QVBoxLayout(title_container)
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(4)
        
        welcome_label = StyledLabel("Welcome to", "info")
        welcome_label.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        title_layout.addWidget(welcome_label)
        
        title = StyledLabel("Authentication Manager", "title")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        title.setWordWrap(True)
        title.setMinimumWidth(260)
        title_layout.addWidget(title)
        
        subtitle = StyledLabel("Your secure credential storage", "info")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        title_layout.addWidget(subtitle)
        
        header_layout.addWidget(title_container, stretch=1)
        
        lock_btn = QPushButton("🔒")
        lock_btn.setToolTip("Lock Vault")
        lock_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        lock_btn.setFixedSize(44, 44)
        lock_btn.setStyleSheet("""
            QPushButton {
                background-color: #e9ecef;
                border: 2px solid #ced4da;
                border-radius: 22px;
                font-size: 22px;
                outline: none;
            }
            QPushButton:focus {
                outline: none;
                border: 2px solid #ced4da;
            }
            QPushButton:hover {
                background-color: #dee2e6;
                border: 2px solid #adb5bd;
            }
            QPushButton:pressed {
                background-color: #ced4da;
            }
        """)
        lock_btn.clicked.connect(self.lock_vault)
        header_layout.addWidget(lock_btn, alignment=Qt.AlignmentFlag.AlignTop)
        
        layout.addWidget(header)


        
        self.stats_grid = QGridLayout()
        self.stats_grid.setContentsMargins(0, 0, 0, 0)
        self.stats_grid.setSpacing(10)
        

        password_count = len(self.pm.list_passwords())
        totp_count = len(self.pm.list_totps())
        

        self.password_card, self.password_count_label = self.create_card(
            "Passwords", 
            password_count, 
            "🔑", 
            lambda: page_signal.emit(3)
        )
        self.stats_grid.addWidget(self.password_card, 0, 0)
        

        self.totp_card, self.totp_count_label = self.create_card(
            "TOTPs", 
            totp_count, 
            "🔐", 
            lambda: page_signal.emit(4)
        )
        self.stats_grid.addWidget(self.totp_card, 0, 1)
        
        layout.addLayout(self.stats_grid)


        
        actions_container = create_section_header("Actions")
        actions_layout = actions_container.layout()
        

        buttons_layout = QHBoxLayout()
        buttons_layout.setContentsMargins(0, 0, 0, 0)
        buttons_layout.setSpacing(15)
        
        add_password_btn = StyledButton("Add Password")
        add_password_btn.clicked.connect(lambda: page_signal.emit(6))
        buttons_layout.addWidget(add_password_btn)
        
        add_totp_btn = StyledButton("Add TOTP")
        add_totp_btn.clicked.connect(lambda: page_signal.emit(7))
        buttons_layout.addWidget(add_totp_btn)
        
        actions_layout.addLayout(buttons_layout)
        
        layout.addWidget(actions_container)
        

        layout.addStretch(1)
        

        
        illustration = QLabel()
        illustration_pixmap = QPixmap("ui/resources/illustration-1.png")
        scaled_pixmap = illustration_pixmap.scaled(
            300,  
            200,  
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation
        )
        illustration.setPixmap(scaled_pixmap)
        illustration.setAlignment(Qt.AlignmentFlag.AlignCenter)
        illustration.setStyleSheet("margin-bottom: 20px;")
        layout.addWidget(illustration)

        
        settings_btn = StyledButton("⚙️ Settings")
        settings_btn.clicked.connect(lambda: page_signal.emit(9))
        settings_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #495057, stop:1 #343a40);
                color: white;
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
        layout.addWidget(settings_btn)
        
    def create_card(self, title, count, icon_text, on_click=None):
        
        card = VaultCard(title, count, icon_text, on_click, self)
        

        count_label = None
        for child in card.findChildren(QLabel):
            if child.text() == str(count):
                count_label = child
                break
                
        return card, count_label
            
    def lock_vault(self):
        self.pm.lock_vault()
        self.page_signal.emit(1)

    def refresh(self):
        

        password_count = len(self.pm.list_passwords())
        totp_count = len(self.pm.list_totps())
        

        if self.password_count_label:
            self.password_count_label.setText(str(password_count))
            
        if self.totp_count_label:
            self.totp_count_label.setText(str(totp_count))
