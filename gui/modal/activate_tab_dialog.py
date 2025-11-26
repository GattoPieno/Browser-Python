import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QDialog, QVBoxLayout, QWidget, QTabWidget,
    QLabel, QLineEdit, QPushButton, QHBoxLayout, QRadioButton, QButtonGroup,
    QDialogButtonBox, QTextEdit, QFormLayout, QGroupBox, QMenu
)
from PyQt6.QtGui import QAction
from PyQt6.QtCore import Qt

class ActivateTabDialog(QDialog):
    """
    Cửa sổ Dialog để cài đặt cho hành động "Activate tab".
    """
    def __init__(self, parent=None, data=None):
        super().__init__(parent)
        self.setWindowTitle("Activate Tab Options")
        self.setMinimumWidth(500)
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint)

        # --- Tạo Layout chính và Tab Widget ---
        self.main_layout = QVBoxLayout(self)
        self.tab_widget = QTabWidget()

        # Tạo các tab
        self.options_tab = self._create_options_tab()
        self.settings_tab = self._create_settings_tab()
        self.note_tab = self._create_note_tab()

        # Thêm các tab vào widget
        self.tab_widget.addTab(self.options_tab, "Options")
        self.tab_widget.addTab(self.settings_tab, "Settings")
        self.tab_widget.addTab(self.note_tab, "Note")

        self.main_layout.addWidget(self.tab_widget)

        # --- Tạo các nút Save / Cancel ---
        self.button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel
        )
        self.button_box.accepted.connect(self.accept) # Tín hiệu "Save"
        self.button_box.rejected.connect(self.reject) # Tín hiệu "Cancel"

        self.main_layout.addWidget(self.button_box)

        # --- Tải dữ liệu vào nếu có ---
        if data is not None:
            self.load_data(data)

    def _create_options_tab(self):
        """Tạo nội dung cho tab "Options"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(15) # Khoảng cách giữa các phần

        # 1. Nhóm Radio Button 'Select type'
        self.type_label = QLabel("Select type")
        self.type_group = QButtonGroup(self) # Nhóm để đảm bảo chỉ 1 cái được chọn
        
        self.radio_index = QRadioButton("Index")
        self.radio_string = QRadioButton("Contains string")
        
        self.type_group.addButton(self.radio_index)
        self.type_group.addButton(self.radio_string)
        
        radio_layout = QHBoxLayout()
        radio_layout.addWidget(self.radio_index)
        radio_layout.addWidget(self.radio_string)
        radio_layout.addStretch() # Đẩy các nút về bên trái

        layout.addWidget(self.type_label)
        layout.addLayout(radio_layout)
        
        # 2. Ô nhập 'Select tab number' / 'Enter tab string'
        # Tiêu đề này sẽ thay đổi
        self.value_label = QLabel("Select tab number") 
        self.value_input = QLineEdit()
        self.value_var_button = self._create_var_button()
        
        value_layout = QHBoxLayout()
        value_layout.addWidget(self.value_input)
        value_layout.addWidget(self.value_var_button)
        
        layout.addWidget(self.value_label)
        layout.addLayout(value_layout)
        
        # Kết nối tín hiệu: khi radio thay đổi, đổi tiêu đề
        self.radio_index.toggled.connect(self.on_radio_toggled)
        self.radio_string.toggled.connect(self.on_radio_toggled)

        layout.addStretch() # Đẩy mọi thứ lên trên
        return widget

    def _create_settings_tab(self):
        """Tạo tab "Settings" giống ảnh: sleep, timeout, result radio"""
        widget = QWidget()
        layout = QFormLayout(widget)
        layout.setSpacing(16)

        self.sleep_input = QLineEdit("0")
        layout.addRow("Sleep time (seconds)", self.sleep_input)

        self.timeout_input = QLineEdit("30")
        layout.addRow("Timeout (seconds)", self.timeout_input)

        result_group = QGroupBox("Result")
        res_layout = QHBoxLayout()
        self.success_radio = QRadioButton("Success node")
        self.fail_radio = QRadioButton("Fail node")
        res_layout.addWidget(self.success_radio)
        res_layout.addWidget(self.fail_radio)
        result_group.setLayout(res_layout)
        layout.addRow(result_group)

        self.success_radio.setChecked(True)
        return widget

    def _create_note_tab(self):
        """Tạo tab "Note" """
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        self.note_input = QTextEdit()
        self.note_input.setPlaceholderText("Enter your notes for this action...")
        layout.addWidget(self.note_input)
        return widget
        
    def _create_var_button(self):
        """Tạo nút màu cam với chữ X và ▼, click hiện menu"""
        button = QPushButton("X \u25BC")  # X and ▼
        button.setFixedSize(30, 30)
        button.setStyleSheet("""
            QPushButton {
                background-color: #e67e22;
                color: white;
                border: 1px solid #e67e22;
                border-radius: 4px;
                font-weight: bold;
                font-size: 16px;
            }
            QPushButton:hover {
                background-color: #d35400;
            }
        """)

        menu = QMenu(button)
        menu.setStyleSheet("""
            QMenu {
                background: white;
                border: 1px solid #e67e22;
            }
            QMenu::item {
                padding: 6px 24px 6px 24px;
            }
            QMenu::item:selected {
                background: #f5cba7;
            }
        """)
        menu.addSection("Variables")
        for var in ["PROFILE_ID", "PROFILE_NAME"]:
            action = QAction(var, button)
            action.triggered.connect(lambda checked, v=var: self.value_input.insert(v))
            menu.addAction(action)
        # Show menu on button click
        button.clicked.connect(lambda: menu.exec(button.mapToGlobal(button.rect().bottomLeft())))
        return button

    def on_radio_toggled(self):
        """Được gọi khi người dùng chọn radio button mới."""
        if self.radio_index.isChecked():
            self.value_label.setText("Select tab number")
        else:
            self.value_label.setText("Enter tab string")

    def load_data(self, data):
        """Tải dữ liệu có sẵn của node vào dialog."""
        find_by = data.get("findBy", "index") # Mặc định là 'index'
        value = data.get("value", "0")      # Mặc định là '0'
        sleep = str(data.get("sleep", "0"))
        timeout = str(data.get("timeout", "30"))
        result = data.get("result", "success")

        if find_by == "index":
            self.radio_index.setChecked(True)
        else:
            self.radio_string.setChecked(True)

        self.value_input.setText(value)
        self.note_input.setPlainText(data.get("note", ""))
        self.sleep_input.setText(sleep)
        self.timeout_input.setText(timeout)
        if result == "fail":
            self.fail_radio.setChecked(True)
        else:
            self.success_radio.setChecked(True)

        # Cập nhật tiêu đề lần đầu
        self.on_radio_toggled()

    def get_data(self):
        """Lấy dữ liệu đã chỉnh sửa từ dialog để lưu lại."""
        find_by = "index"
        if self.radio_string.isChecked():
            find_by = "string"
        return {
            "findBy": find_by,
            "value": self.value_input.text(),
            "note": self.note_input.toPlainText(),
            "sleep": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": "success" if self.success_radio.isChecked() else "fail"
        }


# --- PHẦN ĐỂ CHẠY THỬ NGHIỆM ---
class TestMainWindow(QMainWindow):
    """Cửa sổ chính để test, có 1 nút để mở dialog"""
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Test Mở Dialog")
        
        # Dữ liệu hiện tại của node
        self.current_node_data = {
            "findBy": "index",
            "value": "0",
            "note": "Đây là ghi chú cũ."
        }
        
        self.button = QPushButton("Mở Cài đặt Node 'Activate Tab'")
        self.button.clicked.connect(self.open_dialog)
        self.setCentralWidget(self.button)
        self.setGeometry(300, 300, 300, 200)

    def open_dialog(self):
        """Mở dialog và xử lý kết quả."""
        # Dòng này là cách bạn sẽ gọi trong app chính
        # Truyền dữ liệu hiện tại và 'self' (cửa sổ cha)
        dialog = ActivateTabDialog(self.current_node_data, self)
        
        # .exec() sẽ mở dialog và block cho đến khi người dùng đóng
        if dialog.exec():
            # Người dùng nhấn "Save"
            self.current_node_data = dialog.get_data()
            print("Đã lưu! Dữ liệu mới là:")
            print(self.current_node_data)
        else:
            # Người dùng nhấn "Cancel"
            print("Đã hủy.")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TestMainWindow()
    window.show()
    sys.exit(app.exec())