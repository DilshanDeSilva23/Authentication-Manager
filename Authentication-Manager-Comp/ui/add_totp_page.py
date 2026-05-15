from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLineEdit, QPushButton, QLabel, 
    QMessageBox, QFileDialog, QDialog, QFormLayout, QDialogButtonBox, QHBoxLayout, QStackedWidget, QSizePolicy
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap
import pyotp
import cv2
import numpy as np
import re
import os
from datetime import datetime

from ui.common_styles import StyledLabel, StyledButton, add_form_row

class AddTOTPPage(QWidget):
    
    qr_scanned = Signal(str, str, str, str)  
    
    def __init__(self, page_signal, pm):
        super().__init__()
        self.page_signal = page_signal
        self.pm = pm

        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 20, 30, 30)
        main_layout.setSpacing(10)

        
        title = StyledLabel("Add TOTP", "title")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        main_layout.addWidget(title)

        
        self.wizard = QStackedWidget()
        main_layout.addWidget(self.wizard)

        
        self.choose_method_page = self.create_choose_method_page()
        self.details_page = self.create_details_page()

        
        self.wizard.addWidget(self.choose_method_page)
        self.wizard.addWidget(self.details_page)

        
        self.wizard.setCurrentIndex(0)
        
        
        self.qr_scanned.connect(self.handle_qr_data)

    def create_choose_method_page(self):
        
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)
        
        
        layout.addStretch(1)
        
        
        img_container = QWidget()
        img_layout = QHBoxLayout(img_container)
        img_layout.setContentsMargins(0, 0, 0, 0)
        img_layout.setSpacing(0)
        
        img = QLabel()
        pixmap = QPixmap("ui/resources/illustration-1.png")
        scaled_pixmap = pixmap.scaled(200, 200, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        img.setPixmap(scaled_pixmap)
        img.setAlignment(Qt.AlignmentFlag.AlignCenter)
        img_layout.addWidget(img)
        
        layout.addWidget(img_container)
        
        
        instruction = StyledLabel("Choose how you want to add a TOTP authentication")
        instruction.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        instruction.setWordWrap(True)
        layout.addWidget(instruction)
        
        
        scan_btn = StyledButton("Scan QR Code")
        scan_btn.clicked.connect(self.on_scan_qr)
        layout.addWidget(scan_btn)
        
        import_btn = StyledButton("Import QR Image")
        import_btn.clicked.connect(self.on_import_qr)
        layout.addWidget(import_btn)
        
        manual_btn = StyledButton("Enter Manually")
        manual_btn.clicked.connect(self.on_manual_entry)
        layout.addWidget(manual_btn)
        
        
        back_btn = StyledButton("Back to TOTPs", "secondary")
        back_btn.clicked.connect(lambda: self.page_signal.emit(4))  
        layout.addWidget(back_btn)
        
        
        layout.addStretch(1)
        
        return page
    
    def create_details_page(self):
        
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        
        
        layout.addStretch(1)
        
        
        section_title = StyledLabel("TOTP Details", "subtitle")
        section_title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        layout.addWidget(section_title)
        
        
        self.display_container = QWidget()
        display_layout = QVBoxLayout(self.display_container)
        display_layout.setContentsMargins(0, 0, 0, 0)
        display_layout.setSpacing(5)
        
        
        self.issuer_display = StyledLabel("", "info")
        self.issuer_display.setWordWrap(True)
        display_layout.addWidget(self.issuer_display)
        
        self.account_display = StyledLabel("", "info")
        self.account_display.setWordWrap(True)
        display_layout.addWidget(self.account_display)
        
        layout.addWidget(self.display_container)
        self.display_container.hide()  
        
        
        self.name_ipt = QLineEdit()
        self.name_ipt.setPlaceholderText("Name (e.g., Google Account)")
        add_form_row(layout, "Name:", self.name_ipt, "Enter a descriptive name for this TOTP")

        
        self.secret_ipt = QLineEdit()
        self.secret_ipt.setPlaceholderText("Secret Key (e.g., JBSWY3DPEHPK3PXP)")
        add_form_row(layout, "Secret:", self.secret_ipt, "The secret key used to generate codes")

        
        self.err_label = StyledLabel("", "error")
        layout.addWidget(self.err_label)

        
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(10)
        
        
        save_btn = StyledButton("Save TOTP")
        save_btn.clicked.connect(self.on_save)
        buttons_layout.addWidget(save_btn)
        
        
        back_btn = StyledButton("Back", "secondary")
        back_btn.clicked.connect(self.on_back_to_methods)
        buttons_layout.addWidget(back_btn)
        
        layout.addLayout(buttons_layout)
        
        
        layout.addStretch(1)

        return page
    
    def on_scan_qr(self):
        
        
        self.page_signal.emit(8)
    
    def on_import_qr(self):
        
        file_name, _ = QFileDialog.getOpenFileName(
            self,
            "Select QR Code Image",
            "",
            "Image Files (*.png *.jpg *.jpeg *.bmp)"
        )
        
        if not file_name:
            return
            
        try:
            
            img = cv2.imread(file_name)
            if img is None:
                QMessageBox.critical(self, "Error", "Could not read the image file")
                return
                
            
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            
            detector = cv2.QRCodeDetector()
            
            
            data, bbox, _ = detector.detectAndDecode(gray)
            
            if data:
                
                if data.startswith('otpauth://totp/'):
                    
                    secret, issuer, account = self.parse_otpauth_uri(data)
                
                    
                    if secret:
                        
                        default_name = self.generate_default_name(issuer, account)
                        
                        
                        self.handle_qr_data(default_name, secret, issuer, account)
                    else:
                        QMessageBox.critical(self, "Error", "QR code does not contain a valid secret key")
                else:
                    QMessageBox.critical(self, "Error", "Not a valid TOTP QR code")
            else:
                QMessageBox.critical(self, "Error", "No QR code found in the image")
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error processing image: {str(e)}")

    def on_manual_entry(self):
        
        
        self.name_ipt.clear()
        self.secret_ipt.clear()
        self.err_label.setText("")
        
        
        self.display_container.hide()
        
        
        self.secret_ipt.setReadOnly(False)
        
        
        self.wizard.setCurrentIndex(1)
    
    def on_save(self):
        
        
        if not self.name_ipt.text():
            self.err_label.setText("Name is required.")
            return

        if not self.secret_ipt.text():
            self.err_label.setText("Secret key is required.")
            return
        
        
        try:
            
            secret = self.secret_ipt.text().strip().replace(" ", "").upper()
            
            
            pyotp.TOTP(secret).now()
            
            
            self.pm.add_totp(secret, self.name_ipt.text())
            
            
            self.page_signal.emit(4)
            
        except Exception as e:
            self.err_label.setText(f"Invalid secret key: {str(e)}")
    
    def on_back_to_methods(self):
        
        
        self.wizard.setCurrentIndex(0)
    
    def handle_qr_data(self, name, secret, issuer, account):
        
        
        self.name_ipt.setText(name)
        self.secret_ipt.setText(secret)
        
        
        self.secret_ipt.setReadOnly(True)
        
        
        if issuer or account:
            if issuer:
                self.issuer_display.setText(f"Issuer: {issuer}")
            else:
                self.issuer_display.setText("")
                
            if account:
                self.account_display.setText(f"Account: {account}")
            else:
                self.account_display.setText("")
                
            
            self.display_container.show()
        else:
            
            self.display_container.hide()
        
        
        self.err_label.setText("")
        
        
        self.wizard.setCurrentIndex(1)
    
    def parse_otpauth_uri(self, uri):
        """
        Parse the otpauth URI to extract secret, issuer and account
        
        Format: otpauth://totp/[issuer]:[account]?secret=[secret]&issuer=[issuer]
        
        Returns: (secret, issuer, account)
        """
        secret = None
        issuer = None
        account = None
        
        
        secret_match = re.search(r'secret=([A-Z0-9]+)', uri)
        if secret_match:
            secret = secret_match.group(1)
        
        
        issuer_match = re.search(r'issuer=([^&]+)', uri)
        if issuer_match:
            issuer = issuer_match.group(1)
        
        
        label_match = re.search(r'otpauth://totp/([^?]+)', uri)
        if label_match:
            label = label_match.group(1)
            
            
            if ':' in label:
                label_parts = label.split(':', 1)
                
                
                if not issuer:
                    issuer = label_parts[0]
                
                
                account = label_parts[1]
            else:
                
                account = label
        
        
        if issuer:
            issuer = issuer.replace('%20', ' ')
        if account:
            account = account.replace('%20', ' ')
            
        return secret, issuer, account
    
    def generate_default_name(self, issuer, account):
        
        if issuer and account:
            return f"{issuer}: {account}"
        elif issuer:
            return issuer
        elif account:
            return account
        else:
            return "TOTP" 