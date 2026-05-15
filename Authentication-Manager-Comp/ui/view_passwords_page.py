from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QLineEdit, QListView, 
    QLabel, QAbstractItemView, QHBoxLayout, QFrame, QMenu, QMessageBox,
    QStyledItemDelegate, QApplication, QStyle
)
from PySide6.QtGui import QStandardItemModel, QStandardItem, QIcon, QAction, QClipboard, QTextDocument
from PySide6.QtCore import Qt, QSortFilterProxyModel, QStringListModel, QSize, QPoint

from ui.common_styles import StyledLabel, StyledButton, StyledCard, create_section_header

class PasswordItemDelegate(QStyledItemDelegate):
    def __init__(self, parent=None):
        super().__init__(parent)
        
    def sizeHint(self, option, index):
        text = index.data(Qt.DisplayRole)
        if not text:
            return super().sizeHint(option, index)
            
        
        doc = QTextDocument()
        doc.setHtml(text)
        doc.setTextWidth(option.rect.width() - 16)  
        
        
        return QSize(option.rect.width(), int(doc.size().height()) + 16)
        
    def paint(self, painter, option, index):
        if not index.isValid():
            return super().paint(painter, option, index)
            
        text = index.data(Qt.DisplayRole)
        if not text:
            return super().paint(painter, option, index)
            
        
        painter.save()
        
        
        if option.state & QStyle.State_Selected:
            painter.fillRect(option.rect, option.palette.highlight())
            
        
        text_rect = option.rect.adjusted(8, 4, -8, -4)
            
        
        doc = QTextDocument()
        doc.setHtml(text)
        doc.setTextWidth(text_rect.width())
        
        
        text_height = doc.size().height()
        y_offset = (text_rect.height() - text_height) / 2
        painter.translate(text_rect.left(), text_rect.top() + y_offset)
        
        
        doc.drawContents(painter)
        
        
        painter.restore()

class ViewPasswordsPage(QWidget):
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
        
        title = StyledLabel("Your Passwords", "title")
        title.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        header_layout.addWidget(title)
        
        subtitle = StyledLabel("Securely stored credentials", "info")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        header_layout.addWidget(subtitle)
        
        layout.addWidget(header)
        

        self.search_field = QLineEdit()
        self.search_field.setPlaceholderText("Search passwords...")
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
        self.list_view.clicked.connect(self.on_select)
        self.list_view.setItemDelegate(PasswordItemDelegate(self.list_view))
        self.list_view.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.list_view.customContextMenuRequested.connect(self.show_context_menu)
        self.list_view.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.list_view.setWordWrap(True)
        self.list_view.setUniformItemSizes(False)
        self.list_view.setResizeMode(QListView.ResizeMode.Adjust)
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
        
        layout.addWidget(self.list_view, 1)  


        btn_layout = QVBoxLayout()
        btn_layout.setSpacing(10)
        
        add_btn = StyledButton("＋ Add Password")
        add_btn.clicked.connect(lambda: self.page_signal.emit(6))  
        btn_layout.addWidget(add_btn)
        
        back_btn = StyledButton("← Back to Vault", "secondary")
        back_btn.clicked.connect(lambda: self.page_signal.emit(2))  
        btn_layout.addWidget(back_btn)
        
        layout.addLayout(btn_layout)
        

        self.search_field.textChanged.connect(self.filter_passwords)


        self.load_passwords()
        
    def filter_passwords(self, text):
        
        self.proxy_model.setFilterFixedString(text)

    def show_context_menu(self, position):
        
        index = self.list_view.indexAt(position)
        if not index.isValid():
            return
            

        source_index = self.proxy_model.mapToSource(index)
        item = self.model.itemFromIndex(source_index)
        
        if not item or not item.isEnabled():
            return
            
        password_id = item.data(Qt.UserRole)
        if password_id is None:
            return
            

        menu = QMenu(self)
        menu.addAction("View", lambda: self.view_password(password_id))
        menu.addAction("Copy Username", lambda: self.copy_username(password_id))
        menu.addAction("Copy Password", lambda: self.copy_password(password_id))
        menu.addAction("Delete", lambda: self.delete_password(password_id))
        
        menu.exec(self.list_view.mapToGlobal(position))
        
    def view_password(self, password_id):
        
        page_manager = self.parent()
        if not page_manager:
            print("Error: Cannot find parent PageManager")
            return

        view_password_page = page_manager.widget(5)
        if not view_password_page:
            print("Error: Cannot find ViewPasswordPage at index 5")
            return

        view_password_page.set_password_id(password_id)
        self.page_signal.emit(5)
        
    def copy_username(self, password_id):
        
        rec = self.pm.get_password(password_id)
        if rec and len(rec) > 2:
            clipboard = QApplication.clipboard()
            clipboard.setText(rec[2] or "")
            QMessageBox.information(self, "Copied", "Username copied to clipboard")
            
    def copy_password(self, password_id):
        
        rec = self.pm.get_password(password_id)
        if rec and len(rec) > 3:
            clipboard = QApplication.clipboard()
            clipboard.setText(rec[3] or "")
            QMessageBox.information(self, "Copied", "Password copied to clipboard")
            
    def delete_password(self, password_id):
        
        result = QMessageBox.question(
            self, 
            "Confirm Delete", 
            "Are you sure you want to delete this password?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if result == QMessageBox.StandardButton.Yes:
            try:

                cur = self.pm._PasswordManager__db.cursor()
                cur.execute("DELETE FROM passwords WHERE id = ?", [password_id])
                self.pm._PasswordManager__db.commit()
                self.pm._PasswordManager__save()
                QMessageBox.information(self, "Success", "Password deleted successfully")
                self.load_passwords()  
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete password: {str(e)}")

    def load_passwords(self):
        
        self.model.clear()
        

        passwords = self.pm.list_passwords()
        
        if not passwords:

            item = QStandardItem("No passwords saved yet")
            item.setEnabled(False)
            item.setData(None, Qt.UserRole)
            self.model.appendRow(item)
            return
            

        for rec in passwords:
            _id, name, uid, _, url = rec  
            

            item_text = name or "Unnamed Password"
            details_text = uid or "No username"
            
            
            if url:
                details_text += f" • {url}"
                

            item = QStandardItem()
            

            item.setText(f"<b>{item_text}</b><br><font color='#6c757d'>{details_text}</font>")
            item.setData(_id, Qt.UserRole)
            

            self.model.appendRow(item)

    def refresh(self):
        
        self.load_passwords()

    def on_select(self, index):
        
        source_index = self.proxy_model.mapToSource(index)
        item = self.model.itemFromIndex(source_index)
        
        if not item or not item.isEnabled():
            return  

        password_id = item.data(Qt.UserRole)
        if password_id is None:
            return

        page_manager = self.parent()
        if not page_manager:
            print("Error: Cannot find parent PageManager")
            return

        view_password_page = page_manager.widget(5)
        if not view_password_page:
            print("Error: Cannot find ViewPasswordPage at index 5")
            return

        view_password_page.set_password_id(password_id)
        self.page_signal.emit(5)
