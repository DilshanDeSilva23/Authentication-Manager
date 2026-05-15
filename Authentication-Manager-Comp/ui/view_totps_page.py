from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLineEdit, QPushButton, QListView, 
    QLabel, QMessageBox, QDialog, QFormLayout, QDialogButtonBox,
    QFileDialog, QAbstractItemView, QHBoxLayout, QMenu, QStyledItemDelegate,
    QApplication, QToolButton, QStyle
)
from PySide6.QtGui import QStandardItemModel, QStandardItem, QColor, QAction, QIcon, QFont, QCursor
from PySide6.QtCore import Qt, QSortFilterProxyModel, QTimer, QAbstractListModel, QModelIndex, QSize
import pyotp
import cv2
import numpy as np
from datetime import datetime

from ui.common_styles import StyledLabel, StyledButton, StyledCard, create_section_header

class TOTPItemDelegate(QStyledItemDelegate):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_page = parent
        
    def sizeHint(self, option, index):
        size = super().sizeHint(option, index)
        size.setHeight(60)  
        return size
        
    def paint(self, painter, option, index):
        
        if not index.data(Qt.UserRole):
            super().paint(painter, option, index)
            return
            
        
        self.initStyleOption(option, index)
        
        
        if option.state & QStyle.State_Selected:
            painter.fillRect(option.rect, option.palette.highlight())
        elif option.state & QStyle.State_MouseOver:
            painter.fillRect(option.rect, QColor("#f1f3f5"))
        else:
            painter.fillRect(option.rect, QColor("#ffffff"))
            
        
        totp_id = index.data(Qt.UserRole)
        text = index.data(Qt.DisplayRole)
        
        
        parts = text.split(": ")
        name = parts[0] if len(parts) > 0 else "Unknown"
        
        
        code_time = ""
        if len(parts) > 1:
            code_parts = parts[1].split(" ")
            code = code_parts[0] if len(code_parts) > 0 else ""
            time_remaining = ""
            if len(code_parts) > 1 and "(" in code_parts[1] and ")" in code_parts[1]:
                time_remaining = code_parts[1]
            code_time = f"{code} {time_remaining}" if time_remaining else code
        
        
        painter.save()
        
        
        name_rect = option.rect.adjusted(10, 10, -70, -30)
        painter.setFont(QFont(painter.font().family(), 10, QFont.Bold))
        painter.drawText(name_rect, Qt.AlignVCenter, name)
        
        
        if code_time:
            code_rect = option.rect.adjusted(10, 30, -70, -10)
            painter.setFont(QFont(painter.font().family(), 9))
            painter.setPen(QColor("#6c757d"))
            painter.drawText(code_rect, Qt.AlignVCenter, code_time)
        
        
        delete_rect = option.rect.adjusted(option.rect.width() - 35, 17, -12, -17)
        painter.setPen(Qt.NoPen)
        
        if option.state & QStyle.State_Selected:
            painter.setBrush(QColor("#ba181b"))  # Darker red
        else:
            painter.setBrush(QColor("#e5383b"))  # Regular red
        painter.drawRoundedRect(delete_rect, 5, 5)
        
        
        delete_icon = QIcon("ui/resources/delete.png")
        delete_icon.paint(painter, delete_rect, Qt.AlignCenter)
        
        painter.restore()
        
    def editorEvent(self, event, model, option, index):
        if not index.isValid() or not index.data(Qt.UserRole):
            return False
            
        
        if event.type() == event.Type.MouseButtonRelease:
            delete_rect = option.rect.adjusted(option.rect.width() - 35, 17, -12, -17)
            if delete_rect.contains(event.pos()):
                totp_id = index.data(Qt.UserRole)
                self.parent_page.delete_totp(totp_id)
                return True
                
        return super().editorEvent(event, model, option, index)

class ManualTOTPDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add TOTP Manually")
        
        layout = QFormLayout(self)
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Service name (e.g., Google)")
        layout.addRow("Name:", self.name_input)
        
        self.secret_input = QLineEdit()
        self.secret_input.setPlaceholderText("Secret key")
        layout.addRow("Secret:", self.secret_input)
        
        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel,
            Qt.Horizontal, self
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)
        
    def get_totp_data(self):
        return {
            'name': self.name_input.text().strip(),
            'secret': self.secret_input.text().strip()
        }

class TOTPListItem(QWidget):
    def __init__(self, totp_id, name, code, time_remaining, parent=None, valid=True):
        super().__init__(parent)
        self.totp_id = totp_id
        self.parent_page = parent
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        
        
        info_layout = QVBoxLayout()
        
        self.name_label = QLabel(f"<b>{name or 'Unnamed TOTP'}</b>")
        info_layout.addWidget(self.name_label)
        
        if valid:
            self.code_label = QLabel(f"<font color='#6c757d'>Code: {code} ({time_remaining}s)</font>")
        else:
            self.code_label = QLabel(f"<font color='#e5383b'>Invalid TOTP</font>")
        info_layout.addWidget(self.code_label)
        
        layout.addLayout(info_layout, 1)
        
        
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(5)
        
        
        self.copy_btn = QToolButton()
        self.copy_btn.setText("📋")
        self.copy_btn.setToolTip("Copy code")
        self.copy_btn.clicked.connect(self.copy_code)
        self.copy_btn.setFixedSize(30, 30)
        self.copy_btn.setStyleSheet("""
            QToolButton {
                border: none;
                border-radius: 15px;
                background-color: #343a40;
                color: white;
            }
            QToolButton:hover {
                background-color: #495057;
            }
        """)
        buttons_layout.addWidget(self.copy_btn)
        
        
        self.delete_btn = QToolButton()
        self.delete_btn.setText("🗑️")
        self.delete_btn.setToolTip("Delete TOTP")
        self.delete_btn.clicked.connect(self.delete_totp)
        self.delete_btn.setFixedSize(30, 30)
        self.delete_btn.setStyleSheet("""
            QToolButton {
                border: none;
                border-radius: 15px;
                background-color: #e5383b;
                color: white;
            }
            QToolButton:hover {
                background-color: #ba181b;
            }
        """)
        buttons_layout.addWidget(self.delete_btn)
        
        layout.addLayout(buttons_layout)
        
        if not valid:
            self.copy_btn.setEnabled(False)
    
    def copy_code(self):
        if self.parent_page:
            self.parent_page.copy_code(self.totp_id)
    
    def delete_totp(self):
        if self.parent_page:
            self.parent_page.delete_totp(self.totp_id)

class ViewTOTPsPage(QWidget):
    def __init__(self, page_signal, pm):
        super().__init__()
        self.page_signal = page_signal
        self.pm = pm

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 20, 30, 30)
        layout.setSpacing(15)

        
        header = QWidget()
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(8)
        
        title = StyledLabel("Your TOTPs", "title")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        header_layout.addWidget(title)
        
        subtitle = StyledLabel("Time-based One Time Passwords", "info")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        header_layout.addWidget(subtitle)
        
        layout.addWidget(header)

        
        self.search_field = QLineEdit()
        self.search_field.setPlaceholderText("Search TOTPs...")
        self.search_field.setStyleSheet("""
            QLineEdit {
                font-weight: 400;
                border: 1px solid #ced4da;
                border-radius: 6px;
                padding: 8px 12px;
                background-color: #ffffff;
                color: #212529;
            }
            QLineEdit:focus {
                border: 1px solid #7b2cbf;
            }
        """)
        layout.addWidget(self.search_field)

        
        self.model = QStandardItemModel(self)
        self.proxy_model = QSortFilterProxyModel(self)
        self.proxy_model.setFilterKeyColumn(-1)  
        self.proxy_model.setFilterCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        self.proxy_model.setSourceModel(self.model)

        self.list_view = QListView()
        self.list_view.setProperty("class", "list")
        self.list_view.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.list_view.setModel(self.proxy_model)
        self.list_view.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.list_view.customContextMenuRequested.connect(self.show_context_menu)
        self.list_view.setStyleSheet("""
            QListView {
                background-color: white;
                border: 1px solid #dee2e6;
                border-radius: 6px;
                padding: 4px;
            }
            QListView::item {
                border-bottom: 1px solid #e9ecef;
                padding: 8px;
                margin: 2px 4px;
            }
            QListView::item:hover {
                background-color: #f1f3f5;
            }
            QListView::item:selected {
                background-color: #7b2cbf;
                color: white;
            }
        """)
        
        self.list_view.setItemDelegate(TOTPItemDelegate(self))
        self.list_view.doubleClicked.connect(self.on_double_click)
        
        layout.addWidget(self.list_view, 1)

        
        btn_layout = QVBoxLayout()
        btn_layout.setSpacing(10)

        add_btn = StyledButton("＋ Add TOTP")
        add_btn.clicked.connect(lambda: page_signal.emit(7))
        btn_layout.addWidget(add_btn)

        back_btn = StyledButton("← Back to Vault", "secondary")
        back_btn.clicked.connect(lambda: page_signal.emit(2))
        btn_layout.addWidget(back_btn)

        layout.addLayout(btn_layout)

        
        self.search_field.textChanged.connect(self.filter_totps)

        
        self.timer = None
        self.start_timer()
        
        
        self.load_totps()

    def filter_totps(self, text):
        
        self.proxy_model.setFilterFixedString(text)

    def show_context_menu(self, position):
        
        index = self.list_view.indexAt(position)
        if not index.isValid():
            return
            
        source_index = self.proxy_model.mapToSource(index)
        item = self.model.itemFromIndex(source_index)
        
        if not item or not item.isEnabled():
            return
            
        totp_id = item.data(Qt.UserRole)
        if totp_id is None:
            return
            
        menu = QMenu(self)
        menu.addAction("Copy Current Code", lambda: self.copy_code(totp_id))
        menu.addAction("Delete", lambda: self.delete_totp(totp_id))
        
        menu.exec(self.list_view.mapToGlobal(position))

    def copy_code(self, totp_id):
        
        rec = self.pm.get_totp(totp_id)
        if rec and len(rec) > 2:
            try:
                code = pyotp.TOTP(rec[2]).now()
                clipboard = QApplication.clipboard()
                clipboard.setText(code)
                QMessageBox.information(self, "Copied", "TOTP code copied to clipboard")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Could not generate TOTP code: {str(e)}")

    def delete_totp(self, totp_id):
        
        result = QMessageBox.question(
            self, 
            "Confirm Delete", 
            "Are you sure you want to delete this TOTP?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if result == QMessageBox.StandardButton.Yes:
            try:
                cur = self.pm._PasswordManager__db.cursor()
                cur.execute("DELETE FROM totps WHERE id = ?", [totp_id])
                self.pm._PasswordManager__db.commit()
                self.pm._PasswordManager__save()
                QMessageBox.information(self, "Success", "TOTP deleted successfully")
                self.load_totps()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete TOTP: {str(e)}")

    def start_timer(self):
        if self.timer is None:
            self.timer = self.startTimer(1000)  

    def timerEvent(self, event):
        if event.timerId() == self.timer:
            self.load_totps()  

    def load_totps(self):
        
        
        current_filter = self.search_field.text() if hasattr(self, 'search_field') else ""
        
        self.model.clear()
        
        totps = self.pm.list_totps()
        
        if not totps:
            item = QStandardItem("No TOTPs saved yet")
            item.setEnabled(False)
            item.setData(None, Qt.UserRole)
            self.model.appendRow(item)
            return
            
        for rec in totps:
            _id, name, secret = rec
            item = QStandardItem()
            item.setData(_id, Qt.UserRole)
            
            try:
                code = pyotp.TOTP(secret).now()
                time_remaining = 30 - (datetime.now().second % 30)
                item.setText(f"{name or 'Unnamed TOTP'}: {code} ({time_remaining}s)")
                item.setEnabled(True)
                self.model.appendRow(item)
            except Exception as e:
                print(f"Error generating TOTP code: {str(e)}")
                item.setText(f"{name or 'Unnamed TOTP'} (Invalid)")
                item.setEnabled(False)
                self.model.appendRow(item)
        
        
        if current_filter:
            self.search_field.setText(current_filter)

    def import_qr_code(self):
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
                try:
                    if data.startswith('otpauth://totp/'):
                        secret = data.split('secret=')[1].split('&')[0]
                        name = None
                        if '?issuer=' in data:
                            name = data.split('?issuer=')[1].split('&')[0]

                        self.pm.add_totp(secret, name)
                        self.refresh()
                        QMessageBox.information(self, "Success", "TOTP added successfully")
                    else:
                        QMessageBox.critical(self, "Error", "Not a valid TOTP QR code")
                except Exception as e:
                    QMessageBox.critical(self, "Error", f"Invalid QR code format: {str(e)}")
            else:
                QMessageBox.critical(self, "Error", "No QR code found in the image")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Error processing image: {str(e)}")

    def add_manual_totp(self):
        dialog = ManualTOTPDialog(self)
        if dialog.exec() == QDialog.Accepted:
            data = dialog.get_totp_data()
            if not data['secret']:
                QMessageBox.warning(self, "Error", "Secret key is required")
                return
                
            try:
                pyotp.TOTP(data['secret']).now()
                self.pm.add_totp(data['secret'], data['name'])
                self.refresh()
                QMessageBox.information(self, "Success", "TOTP added successfully")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Invalid secret key: {str(e)}")

    def scan_qr_code(self):
        
        
        self.page_signal.emit(8)

    def refresh(self):
        
        self.load_totps()

    def on_double_click(self, index):
        
        if not index.isValid():
            return
            
        source_index = self.proxy_model.mapToSource(index)
        item = self.model.itemFromIndex(source_index)
        
        if not item or not item.isEnabled():
            return
            
        totp_id = item.data(Qt.UserRole)
        if totp_id is None:
            return
            
        self.copy_code(totp_id)
