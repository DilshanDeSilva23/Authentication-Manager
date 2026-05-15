from PySide6.QtCore import QSize, Signal, Qt
from PySide6.QtWidgets import QApplication, QMainWindow
from PySide6.QtGui import QFontDatabase, QPalette, QColor
import sys

from ui.create_vault_page import CreateVaultPage
from ui.unlock_vault_page import UnlockVaultPage
from ui.view_vault_page import ViewVaultPage
from ui.view_passwords_page import ViewPasswordsPage
from ui.view_totps_page import ViewTOTPsPage
from ui.view_password_page import ViewPasswordPage
from ui.add_password_page import AddPasswordPage
from ui.add_totp_page import AddTOTPPage
from ui.scan_qr_page import ScanQRPage
from ui.settings_page import SettingsPage
from ui.forgot_password_page import ForgotPasswordPage
from ui.setup_security_questions_page import SetupSecurityQuestionsPage
from ui.transitions import SlidingStackedWidget

from password_manager import PasswordManager

class PageManager(SlidingStackedWidget):
    page = Signal(int)
    password = Signal(str)

    def __init__(self):
        super().__init__()
        self.pm = PasswordManager()
        self._initial_load = True


        self.setSpeed(300)  
        self.setVerticalMode(False)  
        self.setWrap(False)  

        self.currentChanged.connect(self.on_page_changed)
        self.page.connect(self.slide_to_page)
        self.password.connect(self.derive_pm_key)

        self.addWidget(CreateVaultPage(self.page, self.password, self.pm))
        self.addWidget(UnlockVaultPage(self.page, self.password, self.pm))
        self.addWidget(ViewVaultPage(self.page, self.pm))
        self.addWidget(ViewPasswordsPage(self.page, self.pm))
        self.addWidget(ViewTOTPsPage(self.page, self.pm))
        self.addWidget(ViewPasswordPage(self.page, self.pm))
        
        
        add_totp_page = AddTOTPPage(self.page, self.pm)
        scan_qr_page = ScanQRPage(self.page)
        
        
        add_totp_page.on_scan_qr = lambda: self.page.emit(8)  
        scan_qr_page.qr_scanned_signal.connect(add_totp_page.qr_scanned)
        
        self.addWidget(AddPasswordPage(self.page, self.pm))
        self.addWidget(add_totp_page)
        self.addWidget(scan_qr_page)
        self.addWidget(SettingsPage(self.page, self.pm))
        self.addWidget(ForgotPasswordPage(self.page, self.pm))
        self.addWidget(SetupSecurityQuestionsPage(self.page, self.pm))  

        self.decide_page()
        self._initial_load = False

    def on_page_changed(self, index: int):
        page = self.widget(index)
        if hasattr(page, "refresh"):
            page.refresh()

    def decide_page(self):
        
        if self.pm.has_vault():
            target_page = 2 if self.pm.has_key() else 1
        else:
            target_page = 0
            

        if self._initial_load:
            self.setCurrentIndex(target_page)
        else:
            self.slide_to_page(target_page)

    def derive_pm_key(self, password):
        if not self.pm.derive_key(password):
            # Unlock failed, show error on UnlockVaultPage
            unlock_page = self.widget(1) # Assuming UnlockVaultPage is always at index 1
            if isinstance(unlock_page, UnlockVaultPage):
                unlock_page.err_label.setText("Invalid password. Please try again.")
                unlock_page.pw_ipt.setText("") # Clear password input
            return # Do not proceed to decide_page
        
        # Clear any previous error message if unlock is successful
        unlock_page = self.widget(1)
        if isinstance(unlock_page, UnlockVaultPage):
            unlock_page.err_label.setText("")
        
        self.decide_page()

    def slide_to_page(self, index):
        
        if isinstance(index, tuple):

            index = index[0]
        if isinstance(index, str):

            page_map = {
                "view_password": 5
            }
            index = page_map.get(index, index)
        
        current = self.currentIndex()
        if index == current:
            return
            

        direction = 1 if index > current else -1
        self.slideToIndex(index, direction)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        

        self.set_light_theme()
        

        font_id = QFontDatabase.addApplicationFont("ui/resources/Roboto-VariableFont_wdth,wght.ttf")
        if font_id >= 0:
            font_family = QFontDatabase.applicationFontFamilies(font_id)[0]
            print(f"Loaded font family: {font_family}")
        
        page_mgr = PageManager()
        self.setFixedSize(QSize(400, 800))
        self.setCentralWidget(page_mgr)
        self.setWindowTitle("Authentication Manager")


        self.setStyleSheet("""
            QWidget {
                font-family: 'Roboto', 'Segoe UI', Arial, sans-serif;
                font-size: 11pt;
                background-color: #f8f9fa;
                color: #212529;
            }
            
            QStackedWidget, QMainWindow {
                background-color: #f8f9fa;
            }
            
            QLabel[class="title"] {
                font-size: 22pt;
                font-weight: 700;
                color: #343a40;
                margin: 0;
                padding: 0;
                background-color: transparent;
            }
            
            QPushButton {
                font-weight: 600;
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #7b2cbf, stop:1 #5a189a);
                color: white;
                border: none;
                padding: 6px 14px;
                border-radius: 6px;
                min-height: 30px;
                margin: 6px 0;
                line-height: 18px;
            }
            
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #9d4edd, stop:1 #7b2cbf);
            }
            
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #5a189a, stop:1 #3c096c);
                border-top: 1px solid #3c096c;
            }
            
            QPushButton[class="danger"] {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #e5383b, stop:1 #ba181b);
            }
            
            QPushButton[class="danger"]:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #f25c54, stop:1 #d90429);
            }
            
            QPushButton[class="danger"]:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #a4161a, stop:1 #660708);
            }
            
            QPushButton[class="success"] {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #52b788, stop:1 #2d6a4f);
            }
            
            QPushButton[class="success"]:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #74c69d, stop:1 #40916c);
            }
            
            QPushButton[class="secondary"] {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #adb5bd, stop:1 #6c757d);
            }
            
            QPushButton[class="secondary"]:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                    stop:0 #ced4da, stop:1 #adb5bd);
            }
            
            QLineEdit, QTextEdit, QPlainTextEdit {
                font-weight: 400;
                border: 1px solid #ced4da;
                border-radius: 6px;
                padding: 8px 12px;
                margin: 5px 0;
                min-height: 30px;
                background-color: #ffffff;
                color: #212529;
            }
            
            QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus {
                border: 1px solid #7b2cbf;
            }
            
            QListView {
                font-weight: 400;
                border: 1px solid #dee2e6;
                border-radius: 6px;
                padding: 4px;
                margin: 6px 0;
                background-color: #ffffff;
                color: #212529;
            }
            
            QListView::item {
                padding: 10px;
                border-bottom: 1px solid #e9ecef;
                background-color: #ffffff;
                color: #212529;
                border-radius: 4px;
                margin: 2px 4px;
            }
            
            QListView::item:hover {
                background-color: #f1f3f5;
            }
            
            QListView::item:selected {
                background-color: #7b2cbf;
                color: white;
            }
            
            QWidget[class="card"] {
                font-weight: 400;
                background: white;
                border: 1px solid #dee2e6;
                border-radius: 8px;
                padding: 16px;
                margin: 8px 0;
            }
            
            QLabel[class="error"] {
                font-weight: 500;
                color: #e5383b;
                margin: 4px 0;
                background-color: transparent;
            }
            
            QLabel[class="success"] {
                font-weight: 500;
                color: #40916c;
                margin: 4px 0;
                background-color: transparent;
            }
            
            QLabel[class="info"] {
                font-weight: 500;
                color: #7b2cbf;
                margin: 4px 0;
                background-color: transparent;
            }
            
            QLabel {
                background-color: transparent;
                color: #495057;
            }
            
            /* Animate button press */
            QPushButton {
            }
        """)
        
    def set_light_theme(self):
        

        if hasattr(Qt, 'AA_DisableWindowContextHelpButton'):  
            QApplication.setAttribute(Qt.AA_DisableHighDpiScaling, True)
        

        light_palette = QPalette()
        

        light_palette.setColor(QPalette.Window, QColor(248, 249, 250))  
        light_palette.setColor(QPalette.WindowText, QColor(33, 37, 41))  
        light_palette.setColor(QPalette.Base, QColor(255, 255, 255))     
        light_palette.setColor(QPalette.AlternateBase, QColor(241, 243, 245)) 
        light_palette.setColor(QPalette.Text, QColor(33, 37, 41))        
        light_palette.setColor(QPalette.Button, QColor(233, 236, 239))   
        light_palette.setColor(QPalette.ButtonText, QColor(33, 37, 41))  
        light_palette.setColor(QPalette.BrightText, QColor(229, 56, 59)) 
        light_palette.setColor(QPalette.Link, QColor(123, 44, 191))      
        light_palette.setColor(QPalette.Highlight, QColor(123, 44, 191)) 
        light_palette.setColor(QPalette.HighlightedText, QColor(255, 255, 255)) 
        

        QApplication.setPalette(light_palette)
        

        if sys.platform == 'win32':
            QApplication.setStyle('Fusion')  

if __name__ == "__main__":
    app = QApplication([])
    

    app.setDesktopSettingsAware(False)
    
    win = MainWindow()
    win.show()
    app.exec()
