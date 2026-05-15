from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit, QHBoxLayout
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt

from ui.common_styles import StyledLabel, StyledButton

class UnlockVaultPage(QWidget):
    def __init__(self, page_signal, password_signal, pm):
        super().__init__()
        self.password_signal = password_signal
        self.page_signal = page_signal
        self.pm = pm

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 20, 30, 30)
        layout.setSpacing(10)
        layout.addStretch(1)


        title = StyledLabel("Unlock Vault", "title")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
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
        layout.addWidget(self.pw_ipt)


        btn = StyledButton("Unlock")
        btn.clicked.connect(lambda: self.password_signal.emit(self.pw_ipt.text()))
        layout.addWidget(btn)

        self.err_label = StyledLabel("", "error")
        layout.addWidget(self.err_label)

        # Forgot Password link
        self.forgot_link = QLabel("Forgot Password?")
        self.forgot_link.setCursor(Qt.CursorShape.PointingHandCursor)
        self.forgot_link.setStyleSheet("""
            QLabel {
                color: #7b2cbf;
                text-decoration: underline;
                background-color: transparent;
            }
            QLabel:hover {
                color: #9d4edd;
            }
        """)
        self.forgot_link.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        self.forgot_link.mousePressEvent = lambda e: self.page_signal.emit(10)
        layout.addWidget(self.forgot_link)

        layout.addStretch(1)
