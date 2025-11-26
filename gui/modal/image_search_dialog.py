from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QTabWidget, QWidget, QFormLayout, QLineEdit, QPushButton, QLabel, QHBoxLayout, QTextEdit,
    QGroupBox, QRadioButton, QSlider, QCheckBox, QComboBox
)
from PyQt6.QtCore import Qt

class ImageSearchDialog(QDialog):
    """Dialog for Image Search node"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Image Search Node")
        self.resize(600, 420)
        layout = QVBoxLayout(self)
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        # ===== TAB OPTIONS =====
        opt_tab = QWidget()
        opt_layout = QFormLayout(opt_tab)
        # Input base64 image
        img_row = QHBoxLayout()
        self.img_edit = QLineEdit()
        self.img_edit.setPlaceholderText("Base64 of input image")
        self.img_btn = QPushButton("{x}")
        self.img_btn.setStyleSheet("background-color: #FFA726; color: white; font-weight: bold;")
        self.img_btn.setFixedWidth(48)
        self.img_btn.clicked.connect(self.show_img_menu)
        img_row.addWidget(self.img_edit)
        img_row.addWidget(self.img_btn)
        img_container = QWidget()
        img_container.setLayout(img_row)
        opt_layout.addRow(QLabel("Input base64 image"), img_container)
        # Threshold
        self.threshold_slider = QSlider(Qt.Orientation.Horizontal)
        self.threshold_slider.setMinimum(0)
        self.threshold_slider.setMaximum(100)
        self.threshold_slider.setValue(70)
        self.threshold_slider.setSingleStep(1)
        self.threshold_slider.valueChanged.connect(self.update_threshold_label)
        self.threshold_label = QLabel("Threshold 0.7")
        opt_layout.addRow(self.threshold_label, self.threshold_slider)
        # Algorithm
        algo_row = QHBoxLayout()
        self.tpl_radio = QRadioButton("Tpl")
        self.kaze_radio = QRadioButton("Kaze")
        self.tpl_radio.setChecked(True)
        algo_row.addWidget(self.tpl_radio)
        algo_row.addWidget(self.kaze_radio)
        rgb_row = QHBoxLayout()
        self.rgb_enable = QCheckBox("Enable")
        self.rgb_enable.setChecked(True)
        rgb_row.addWidget(QLabel("RGB"))
        rgb_row.addWidget(self.rgb_enable)
        algo_container = QWidget()
        algo_container.setLayout(algo_row)
        rgb_container = QWidget()
        rgb_container.setLayout(rgb_row)
        algo_full_row = QHBoxLayout()
        algo_full_row.addWidget(algo_container)
        algo_full_row.addWidget(rgb_container)
        algo_full_container = QWidget()
        algo_full_container.setLayout(algo_full_row)
        opt_layout.addRow(QLabel("Algorithm"), algo_full_container)
        # Index image
        idx_row = QHBoxLayout()
        self.idx_edit = QLineEdit()
        self.idx_edit.setPlaceholderText("")
        self.idx_btn = QPushButton("{x}")
        self.idx_btn.setStyleSheet("background-color: #FFA726; color: white; font-weight: bold;")
        self.idx_btn.setFixedWidth(48)
        self.idx_btn.clicked.connect(self.show_idx_menu)
        idx_row.addWidget(self.idx_edit)
        idx_row.addWidget(self.idx_btn)
        idx_container = QWidget()
        idx_container.setLayout(idx_row)
        # Image preview (placeholder)
        preview_label = QLabel("Image preview")
        opt_layout.addRow(QLabel("Index image (default first match)"), idx_container)
        opt_layout.addRow(preview_label)
        # Target position
        tgt_row = QHBoxLayout()
        self.tgt_edit = QLineEdit()
        self.tgt_edit.setPlaceholderText("")
        self.tgt_btn = QPushButton("{x}")
        self.tgt_btn.setStyleSheet("background-color: #FFA726; color: white; font-weight: bold;")
        self.tgt_btn.setFixedWidth(48)
        self.tgt_btn.clicked.connect(self.show_tgt_menu)
        tgt_row.addWidget(self.tgt_edit)
        tgt_row.addWidget(self.tgt_btn)
        tgt_container = QWidget()
        tgt_container.setLayout(tgt_row)
        opt_layout.addRow(QLabel("Target position (default center)"), tgt_container)
        # Advanced
        self.advanced_label = QLabel("Advanced")
        opt_layout.addRow(self.advanced_label)
        # Action
        action_row = QHBoxLayout()
        self.click_radio = QRadioButton("Click")
        self.do_nothing_radio = QRadioButton("Do nothing")
        self.click_radio.setChecked(True)
        action_row.addWidget(self.click_radio)
        action_row.addWidget(self.do_nothing_radio)
        action_container = QWidget()
        action_container.setLayout(action_row)
        opt_layout.addRow(QLabel("Action"), action_container)
        # Output variable
        self.output_var_combo = QComboBox()
        self.output_var_combo.setEditable(True)
        self.output_var_combo.addItems(["", "PROFILE_ID", "PROFILE_NAME"])
        self.output_var_btn = QPushButton("{x}")
        self.output_var_btn.setStyleSheet("background-color: #FFA726; color: white; font-weight: bold;")
        self.output_var_btn.setFixedWidth(48)
        self.output_var_btn.clicked.connect(self.show_output_var_menu)
        output_var_row = QHBoxLayout()
        output_var_row.addWidget(self.output_var_combo)
        output_var_row.addWidget(self.output_var_btn)
        output_var_container = QWidget()
        output_var_container.setLayout(output_var_row)
        opt_layout.addRow(QLabel("Output variable (Optional)"), output_var_container)
        # Output coordinate
        self.output_coord_edit = QLineEdit()
        self.output_coord_edit.setPlaceholderText("Output coordinate: [x, y]")
        self.output_coord_btn = QPushButton("{x}")
        self.output_coord_btn.setStyleSheet("background-color: #FFA726; color: white; font-weight: bold;")
        self.output_coord_btn.setFixedWidth(48)
        self.output_coord_btn.clicked.connect(self.show_output_coord_menu)
        output_coord_row = QHBoxLayout()
        output_coord_row.addWidget(self.output_coord_edit)
        output_coord_row.addWidget(self.output_coord_btn)
        output_coord_container = QWidget()
        output_coord_container.setLayout(output_coord_row)
        opt_layout.addRow(QLabel("Output coordinate: [x, y]"), output_coord_container)
        # Time holding mouse down
        hold_row = QHBoxLayout()
        self.hold_edit = QLineEdit()
        self.hold_edit.setPlaceholderText("Default no holding")
        self.hold_btn = QPushButton("{x}")
        self.hold_btn.setStyleSheet("background-color: #FFA726; color: white; font-weight: bold;")
        self.hold_btn.setFixedWidth(48)
        self.hold_btn.clicked.connect(self.show_hold_menu)
        hold_row.addWidget(self.hold_edit)
        hold_row.addWidget(self.hold_btn)
        hold_container = QWidget()
        hold_container.setLayout(hold_row)
        opt_layout.addRow(QLabel("Time holding mouse down before release (seconds)"), hold_container)
        self.tabs.addTab(opt_tab, "Options")

        # ===== TAB SETTINGS =====
        set_tab = QWidget()
        set_tab_layout = QVBoxLayout(set_tab)
        set_tab_layout.setContentsMargins(8, 8, 8, 8)
        set_tab_layout.setSpacing(12)
        settings_group = QGroupBox()
        settings_group.setStyleSheet("QGroupBox { border: 1px solid #d3d3d3; border-radius: 8px; margin-top: 8px; background: #fafbfc; } ")
        settings_layout = QFormLayout(settings_group)
        settings_layout.setSpacing(16)
        settings_layout.setContentsMargins(12, 12, 12, 12)
        # Sleep time
        sleep_layout = QHBoxLayout()
        self.sleep_input = QLineEdit("0")
        self.sleep_input.setMinimumHeight(32)
        self.sleep_btn = QPushButton("{x}")
        self.sleep_btn.setFixedWidth(40)
        sleep_layout.addWidget(self.sleep_input)
        sleep_layout.addWidget(self.sleep_btn)
        settings_layout.addRow("Sleep time (seconds) before run this node (0 to disable)", sleep_layout)
        # Timeout
        timeout_layout = QHBoxLayout()
        self.timeout_input = QLineEdit("30")
        self.timeout_input.setMinimumHeight(32)
        self.timeout_btn = QPushButton("{x}")
        self.timeout_btn.setFixedWidth(40)
        timeout_layout.addWidget(self.timeout_input)
        timeout_layout.addWidget(self.timeout_btn)
        settings_layout.addRow("Timeout (seconds) runtime for this node (0 to disable)", timeout_layout)
        set_tab_layout.addWidget(settings_group)
        # Result after run group
        result_group = QGroupBox("Result after run")
        result_group.setStyleSheet("QGroupBox { border: 1px solid #d3d3d3; border-radius: 8px; margin-top: 8px; background: #fff; } ")
        result_layout = QHBoxLayout(result_group)
        self.result_success = QRadioButton("Click")
        self.result_fail = QRadioButton("Do nothing")
        self.result_success.setChecked(True)
        result_layout.addWidget(self.result_success)
        result_layout.addWidget(self.result_fail)
        set_tab_layout.addWidget(result_group)
        self.tabs.addTab(set_tab, "Settings")

        # ===== TAB NOTE =====
        note_tab = QWidget()
        note_layout = QVBoxLayout(note_tab)
        self.note_edit = QTextEdit()
        self.note_edit.setPlaceholderText("Write note for this node...")
        note_layout.addWidget(self.note_edit)
        self.tabs.addTab(note_tab, "Note")

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        self.save_btn = QPushButton("Save")
        self.cancel_btn = QPushButton("Cancel")
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.cancel_btn)
        layout.addLayout(btn_layout)
        self.cancel_btn.clicked.connect(self.reject)
        self.save_btn.clicked.connect(self.accept)

    def update_threshold_label(self):
        self.threshold_label.setText(f"Threshold {self.threshold_slider.value()/100:.2f}")

    def show_img_menu(self):
        from PyQt6.QtWidgets import QMenu
        menu = QMenu()
        menu.addAction("PROFILE_ID", lambda: self.img_edit.setText("PROFILE_ID"))
        menu.addAction("PROFILE_NAME", lambda: self.img_edit.setText("PROFILE_NAME"))
        menu.exec(self.img_btn.mapToGlobal(self.img_btn.rect().bottomLeft()))
    def show_idx_menu(self):
        from PyQt6.QtWidgets import QMenu
        menu = QMenu()
        menu.addAction("PROFILE_ID", lambda: self.idx_edit.setText("PROFILE_ID"))
        menu.addAction("PROFILE_NAME", lambda: self.idx_edit.setText("PROFILE_NAME"))
        menu.exec(self.idx_btn.mapToGlobal(self.idx_btn.rect().bottomLeft()))
    def show_tgt_menu(self):
        from PyQt6.QtWidgets import QMenu
        menu = QMenu()
        menu.addAction("PROFILE_ID", lambda: self.tgt_edit.setText("PROFILE_ID"))
        menu.addAction("PROFILE_NAME", lambda: self.tgt_edit.setText("PROFILE_NAME"))
        menu.exec(self.tgt_btn.mapToGlobal(self.tgt_btn.rect().bottomLeft()))
    def show_output_var_menu(self):
        from PyQt6.QtWidgets import QMenu
        menu = QMenu()
        menu.addAction("PROFILE_ID", lambda: self.output_var_combo.setEditText("PROFILE_ID"))
        menu.addAction("PROFILE_NAME", lambda: self.output_var_combo.setEditText("PROFILE_NAME"))
        menu.exec(self.output_var_btn.mapToGlobal(self.output_var_btn.rect().bottomLeft()))
    def show_output_coord_menu(self):
        from PyQt6.QtWidgets import QMenu
        menu = QMenu()
        menu.addAction("PROFILE_ID", lambda: self.output_coord_edit.setText("PROFILE_ID"))
        menu.addAction("PROFILE_NAME", lambda: self.output_coord_edit.setText("PROFILE_NAME"))
        menu.exec(self.output_coord_btn.mapToGlobal(self.output_coord_btn.rect().bottomLeft()))
    def show_hold_menu(self):
        from PyQt6.QtWidgets import QMenu
        menu = QMenu()
        menu.addAction("PROFILE_ID", lambda: self.hold_edit.setText("PROFILE_ID"))
        menu.addAction("PROFILE_NAME", lambda: self.hold_edit.setText("PROFILE_NAME"))
        menu.exec(self.hold_btn.mapToGlobal(self.hold_btn.rect().bottomLeft()))
    def set_data(self, data: dict):
        self.img_edit.setText(data.get("input_image", ""))
        self.threshold_slider.setValue(int(float(data.get("threshold", "0.7"))*100))
        self.tpl_radio.setChecked(data.get("algorithm", "tpl") == "tpl")
        self.kaze_radio.setChecked(data.get("algorithm", "tpl") == "kaze")
        self.rgb_enable.setChecked(data.get("rgb_enable", True))
        self.idx_edit.setText(data.get("index_image", ""))
        self.tgt_edit.setText(data.get("target_position", ""))
        self.click_radio.setChecked(data.get("action", "click") == "click")
        self.do_nothing_radio.setChecked(data.get("action", "click") == "do_nothing")
        self.output_var_combo.setEditText(data.get("output_variable", ""))
        self.output_coord_edit.setText(data.get("output_coordinate", ""))
        self.hold_edit.setText(data.get("hold_time", ""))
        self.sleep_input.setText(data.get("sleep", "0"))
        self.timeout_input.setText(data.get("timeout", "30"))
        self.result_success.setChecked(data.get("result", "click") == "click")
        self.result_fail.setChecked(data.get("result", "click") == "do_nothing")
        self.note_edit.setPlainText(data.get("note", ""))
    def get_data(self):
        return {
            "input_image": self.img_edit.text(),
            "threshold": f"{self.threshold_slider.value()/100:.2f}",
            "algorithm": "tpl" if self.tpl_radio.isChecked() else "kaze",
            "rgb_enable": self.rgb_enable.isChecked(),
            "index_image": self.idx_edit.text(),
            "target_position": self.tgt_edit.text(),
            "action": "click" if self.click_radio.isChecked() else "do_nothing",
            "output_variable": self.output_var_combo.currentText(),
            "output_coordinate": self.output_coord_edit.text(),
            "hold_time": self.hold_edit.text(),
            "sleep": self.sleep_input.text(),
            "timeout": self.timeout_input.text(),
            "result": "click" if self.result_success.isChecked() else "do_nothing",
            "note": self.note_edit.toPlainText(),
        }
