from PySide6.QtWidgets import QWidget, QVBoxLayout, QLineEdit
from PySide6.QtCore import Qt

from ui.common_styles import StyledLabel, StyledButton, add_form_row

class AddPasswordPage(QWidget):
    def __init__(self, page_signal, pm):
        super().__init__()
        self.pm = pm
        self.page_signal = page_signal

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 20, 30, 30)
        layout.setSpacing(10)


        title = StyledLabel("Add Password", "title")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        title.setMinimumHeight(40)
        layout.addWidget(title)


        self.name_ipt = QLineEdit()
        self.name_ipt.setPlaceholderText("Name")
        add_form_row(layout, "Name:", self.name_ipt, "Enter a descriptive name for this password")

        self.username_ipt = QLineEdit()
        self.username_ipt.setPlaceholderText("Username or Email")
        add_form_row(layout, "Username/Email:", self.username_ipt, "Enter your username or email address")

        self.password_ipt = QLineEdit()
        self.password_ipt.setPlaceholderText("Password")
        self.password_ipt.setEchoMode(QLineEdit.EchoMode.Password)
        add_form_row(layout, "Password:", self.password_ipt)

        self.url_ipt = QLineEdit()
        self.url_ipt.setPlaceholderText("URL")
        add_form_row(layout, "URL:", self.url_ipt, "Optional website address")


        self.err_label = StyledLabel("", "error")
        layout.addWidget(self.err_label)


        btn = StyledButton("Add")
        btn.clicked.connect(self.on_add)
        layout.addWidget(btn)

        back_btn = StyledButton("Back to Passwords", "secondary")
        back_btn.clicked.connect(lambda: page_signal.emit(3))
        layout.addWidget(back_btn)
        layout.addStretch(1)  

    def on_add(self):
        if not self.name_ipt.text():
            self.err_label.setText("Name is required.")
            return
        if not self.password_ipt.text():
            self.err_label.setText("Password is required.")
            return
        self.err_label.setText("")
        self.pm.add_password(
            self.name_ipt.text(),
            self.username_ipt.text(),
            self.password_ipt.text(),
            self.url_ipt.text()
        )

        self.page_signal.emit(3)
