from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit, QHBoxLayout
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt

from ui.common_styles import StyledLabel, StyledButton

class SetupSecurityQuestionsPage(QWidget):
    def __init__(self, page_signal, pm):
        super().__init__()
        self.page_signal = page_signal
        self.pm = pm

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 20, 30, 30)
        layout.setSpacing(10)

        layout.addStretch(1)

        title = StyledLabel("Security Questions", "title")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        title.setMinimumHeight(40)
        layout.addWidget(title)

        img_container = QWidget()
        img_layout = QHBoxLayout(img_container)
        img_layout.setContentsMargins(0, 0, 0, 0)
        img_layout.setSpacing(0)

        img = QLabel()
        pixmap = QPixmap("ui/resources/logo.png")

        scaled_pixmap = pixmap.scaled(180, 180, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        img.setPixmap(scaled_pixmap)
        img.setAlignment(Qt.AlignmentFlag.AlignCenter)
        img_layout.addWidget(img)

        layout.addWidget(img_container)

        info = StyledLabel(
            "Set up two security questions to recover your vault if you forget your password.",
            "info"
        )
        info.setWordWrap(True)
        info.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        layout.addWidget(info)

        # Question 1
        q1_label = StyledLabel("Question 1", "info")
        q1_label.setStyleSheet("font-weight: 600; font-size: 12px; color: #343a40; background-color: transparent; margin-top: 8px;")
        layout.addWidget(q1_label)

        self.q1_ipt = QLineEdit()
        self.q1_ipt.setPlaceholderText("e.g. What was your first pet's name?")
        layout.addWidget(self.q1_ipt)

        self.a1_ipt = QLineEdit()
        self.a1_ipt.setPlaceholderText("Answer")
        layout.addWidget(self.a1_ipt)

        # Question 2
        q2_label = StyledLabel("Question 2", "info")
        q2_label.setStyleSheet("font-weight: 600; font-size: 12px; color: #343a40; background-color: transparent; margin-top: 8px;")
        layout.addWidget(q2_label)

        self.q2_ipt = QLineEdit()
        self.q2_ipt.setPlaceholderText("e.g. What city were you born in?")
        layout.addWidget(self.q2_ipt)

        self.a2_ipt = QLineEdit()
        self.a2_ipt.setPlaceholderText("Answer")
        layout.addWidget(self.a2_ipt)

        self.err_label = StyledLabel("", "error")
        layout.addWidget(self.err_label)

        btn = StyledButton("Create Vault")
        btn.clicked.connect(self.on_finish)
        layout.addWidget(btn)

        back_btn = StyledButton("Back")
        back_btn.setProperty("class", "secondary")
        back_btn.clicked.connect(lambda: self.page_signal.emit(0))
        layout.addWidget(back_btn)

        layout.addStretch(1)

    def refresh(self):
        self.q1_ipt.clear()
        self.a1_ipt.clear()
        self.q2_ipt.clear()
        self.a2_ipt.clear()
        self.err_label.setText("")

    def on_finish(self):
        q1 = self.q1_ipt.text().strip()
        a1 = self.a1_ipt.text().strip()
        q2 = self.q2_ipt.text().strip()
        a2 = self.a2_ipt.text().strip()

        if not q1 or not a1:
            self.err_label.setText("Please fill in question 1 and its answer.")
            return
        if not q2 or not a2:
            self.err_label.setText("Please fill in question 2 and its answer.")
            return

        password = self.pm.get_temp_password()
        if not password:
            self.err_label.setText("Session expired. Please start over.")
            return

        self.err_label.setText("")
        self.pm.derive_key(password)
        self.pm.save_security_questions(q1, a1, q2, a2)
        self.pm.clear_temp_password()
        self.page_signal.emit(2)
