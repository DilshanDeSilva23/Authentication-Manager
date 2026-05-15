from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout, QSizePolicy
)
from PySide6.QtCore import Qt, Signal, QTimer, QSize
from PySide6.QtGui import QPixmap, QImage
from PySide6.QtMultimedia import QCamera, QMediaCaptureSession, QVideoFrame, QVideoSink
import cv2
import numpy as np
import re

from ui.common_styles import StyledLabel, StyledButton

class ScanQRPage(QWidget):
    
    qr_scanned_signal = Signal(str, str, str, str)  
    
    def __init__(self, page_signal, parent=None):
        super().__init__(parent)
        self.page_signal = page_signal
        
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(30, 20, 30, 30)
        main_layout.setSpacing(20)
        
        
        title = StyledLabel("Scan QR Code", "title")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        main_layout.addWidget(title)
        
        
        instruction = StyledLabel("Position the QR code within the frame")
        instruction.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        instruction.setWordWrap(True)
        main_layout.addWidget(instruction)
        
        
        self.preview_container = QWidget()
        self.preview_container.setMinimumHeight(300)
        self.preview_container.setSizePolicy(
            QSizePolicy.Policy.Expanding, 
            QSizePolicy.Policy.Expanding
        )
        
        preview_layout = QVBoxLayout(self.preview_container)
        preview_layout.setContentsMargins(0, 0, 0, 0)
        
        
        self.preview_label = QLabel()
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.preview_label.setMinimumSize(300, 300)
        preview_layout.addWidget(self.preview_label)
        
        
        self.qr_illustration = QLabel()
        pixmap = QPixmap("ui/resources/illustration-2.png")
        scaled_pixmap = pixmap.scaled(200, 200, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        self.qr_illustration.setPixmap(scaled_pixmap)
        self.qr_illustration.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.qr_illustration.setStyleSheet("background-color: transparent;")
        
        
        preview_layout.addWidget(self.qr_illustration)
        
        main_layout.addWidget(self.preview_container)
        
        
        self.status_label = StyledLabel("Initializing camera...", "info")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        main_layout.addWidget(self.status_label)
        
        
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(10)
        
        
        cancel_btn = StyledButton("Cancel", "secondary")
        cancel_btn.clicked.connect(self.on_cancel)
        buttons_layout.addWidget(cancel_btn)
        
        main_layout.addLayout(buttons_layout)
        
        
        self.camera = None
        self.camera_session = None
        self.video_sink = None
        
        
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.process_frame)
        self.current_frame = None
        
        
        self.qr_found = False
    
    def showEvent(self, event):
        
        super().showEvent(event)
        self.initialize_camera()
    
    def hideEvent(self, event):
        
        self.stop_camera()
        super().hideEvent(event)
    
    def initialize_camera(self):
        
        try:
            self.status_label.setText("Starting camera...")
            
            
            self.camera = QCamera()
            
            
            self.camera_session = QMediaCaptureSession()
            self.camera_session.setCamera(self.camera)
            
            
            self.video_sink = QVideoSink(self)
            self.video_sink.videoFrameChanged.connect(self.handle_frame)
            self.camera_session.setVideoSink(self.video_sink)
            
            
            self.camera.start()
            
            
            self.timer.start(100)  
            
            self.status_label.setText("Looking for QR code...")
            self.qr_illustration.hide()  
            
        except Exception as e:
            self.status_label.setText(f"Camera error: {str(e)}")
            
    
    def stop_camera(self):
        
        if self.timer.isActive():
            self.timer.stop()
        
        if self.camera:
            self.camera.stop()
            self.camera = None
        
        if self.camera_session:
            self.camera_session.setCamera(None)
            self.camera_session = None
        
        self.video_sink = None
        self.qr_illustration.show()  
    
    def handle_frame(self, frame):
        
        if frame.isValid() and not self.qr_found:
            try:
                
                image = frame.toImage()
                if not image.isNull():
                    
                    self.current_frame = image
                    
                    
                    pixmap = QPixmap.fromImage(image)
                    if not pixmap.isNull():
                        self.preview_label.setPixmap(pixmap.scaled(
                            self.preview_label.width(),
                            self.preview_label.height(),
                            Qt.AspectRatioMode.KeepAspectRatio
                        ))
            except Exception as e:
                print(f"Error handling frame: {str(e)}")
                
    
    def process_frame(self):
        
        if self.current_frame is None or self.qr_found:
            return
        
        try:
            
            width = self.current_frame.width()
            height = self.current_frame.height()
            
            
            copy_image = self.current_frame.copy()
            
            
            bytes_per_line = copy_image.bytesPerLine()
            ptr = copy_image.constBits()
            
            
            buffer = np.array(ptr).reshape(height, bytes_per_line // 4, 4)
            
            if bytes_per_line != width * 4:
                buffer = buffer[:, :width]
            
            
            bgr_img = cv2.cvtColor(buffer, cv2.COLOR_RGBA2BGR)
            
            
            gray = cv2.cvtColor(bgr_img, cv2.COLOR_BGR2GRAY)
            
            
            detector = cv2.QRCodeDetector()
            
            
            data, bbox, _ = detector.detectAndDecode(gray)
            
            if data and data.startswith('otpauth://totp/'):
                
                self.qr_found = True
                self.status_label.setText("QR code found! Processing...")
                
                
                secret, issuer, account = self.parse_otpauth_uri(data)
                
                if secret:
                    
                    default_name = self.generate_default_name(issuer, account)
                    
                    
                    QTimer.singleShot(500, lambda: self.handle_successful_scan(default_name, secret, issuer, account))
                else:
                    self.status_label.setText("Invalid TOTP QR code. Missing secret key.")
                    
                    self.qr_found = False
            
        except Exception as e:
            self.status_label.setText(f"Error processing frame: {str(e)}")
            print(f"Frame processing error: {str(e)}")  
            self.qr_found = False  
    
    def handle_successful_scan(self, name, secret, issuer, account):
        
        
        self.stop_camera()
        
        
        self.qr_scanned_signal.emit(name, secret, issuer, account)
        
        
        self.page_signal.emit(7)  
    
    def on_cancel(self):
        
        self.stop_camera()
        
        self.page_signal.emit(7)  
    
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