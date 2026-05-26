from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QComboBox, QPushButton, QFrame,
    QSystemTrayIcon, QMenu, QAction, QApplication, QSizePolicy,
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon, QPixmap, QPainter, QColor, QBrush

from .constants import Mode, Phase, DURATIONS, PHASE_COLORS, PHASE_NAMES
from .timer_engine import TimerEngine
from .database import Database
from .widgets import CircularProgressWidget
from .styles import MAIN_STYLESHEET


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("番茄钟")
        self.setMinimumSize(450, 520)
        self.resize(480, 580)

        self._icon = self._create_app_icon()
        self.setWindowIcon(self._icon)

        self.engine = TimerEngine(self)
        self.db = Database()

        self._setup_ui()
        self._setup_tray()
        self._connect_signals()
        self._refresh_stats()
        self._update_time_display(self.engine.remaining)

        self.setStyleSheet(MAIN_STYLESHEET)

    def _create_app_icon(self) -> QIcon:
        pixmap = QPixmap(64, 64)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setBrush(QBrush(QColor("#E74C3C")))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(4, 8, 56, 52)
        painter.setBrush(QBrush(QColor("#27AE60")))
        painter.drawEllipse(26, 2, 12, 10)
        painter.end()
        return QIcon(pixmap)

    def _setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)

        # Mode selector
        mode_row = QHBoxLayout()
        mode_label = QLabel("模式:")
        mode_label.setObjectName("modeLabel")
        self.mode_combo = QComboBox()
        for mode in Mode:
            self.mode_combo.addItem(mode.value, mode)
        mode_row.addWidget(mode_label)
        mode_row.addWidget(self.mode_combo)
        mode_row.addStretch()
        layout.addLayout(mode_row)

        # Circular progress (expanding, takes available space)
        progress_row = QHBoxLayout()
        progress_row.addStretch()
        self.progress_widget = CircularProgressWidget()
        self.progress_widget.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        progress_row.addWidget(self.progress_widget, 1)
        progress_row.addStretch()
        layout.addLayout(progress_row, 1)

        # Control buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)

        self.start_btn = QPushButton("开始")
        self.start_btn.setObjectName("startButton")
        self.reset_btn = QPushButton("重置")
        self.skip_btn = QPushButton("跳过")

        btn_row.addStretch()
        btn_row.addWidget(self.start_btn)
        btn_row.addWidget(self.reset_btn)
        btn_row.addWidget(self.skip_btn)
        btn_row.addStretch()
        layout.addLayout(btn_row)

        # Separator
        separator = QFrame()
        separator.setObjectName("separator")
        separator.setFrameShape(QFrame.HLine)
        layout.addWidget(separator)

        # Stats section
        stats_layout = QVBoxLayout()
        stats_layout.setSpacing(6)

        stats_header = QLabel("今日统计")
        stats_header.setObjectName("statsHeader")
        stats_layout.addWidget(stats_header)

        self.count_label = QLabel("完成番茄数: 0")
        self.count_label.setObjectName("statsValue")
        stats_layout.addWidget(self.count_label)

        self.time_label = QLabel("专注总时长: 0分钟")
        self.time_label.setObjectName("statsValue")
        stats_layout.addWidget(self.time_label)

        layout.addLayout(stats_layout)

    def _setup_tray(self):
        self.tray_icon = QSystemTrayIcon(self._icon, self)

        tray_menu = QMenu()
        show_action = tray_menu.addAction("显示窗口")
        show_action.triggered.connect(self._show_window)
        self.tray_toggle_action = tray_menu.addAction("开始")
        self.tray_toggle_action.triggered.connect(self._toggle_timer)
        reset_action = tray_menu.addAction("重置")
        reset_action.triggered.connect(self.engine.reset)
        tray_menu.addSeparator()
        quit_action = tray_menu.addAction("退出")
        quit_action.triggered.connect(self._quit_app)

        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.activated.connect(self._tray_activated)
        self.tray_icon.setToolTip("番茄钟")
        self.tray_icon.show()

    def _connect_signals(self):
        self.engine.tick.connect(self._update_time_display)
        self.engine.phase_completed.connect(self._on_phase_completed)
        self.engine.state_changed.connect(self._on_state_changed)
        self.engine.phase_changed.connect(self._on_phase_changed)

        self.start_btn.clicked.connect(self._toggle_timer)
        self.reset_btn.clicked.connect(self.engine.reset)
        self.skip_btn.clicked.connect(self.engine.skip)
        self.mode_combo.currentIndexChanged.connect(self._on_mode_changed)

    def _toggle_timer(self):
        if self.engine.is_running:
            self.engine.pause()
        else:
            self.engine.start()

    def _on_mode_changed(self, index):
        mode = self.mode_combo.itemData(index)
        self.engine.set_mode(mode)

    def _update_time_display(self, remaining: int):
        minutes, seconds = divmod(remaining, 60)
        time_str = f"{minutes:02d}:{seconds:02d}"
        self.progress_widget.set_time_text(time_str)

        total = self.engine.total_duration
        elapsed = total - remaining
        progress = elapsed / total if total > 0 else 0
        self.progress_widget.set_progress(progress)

        self.tray_icon.setToolTip(
            f"番茄钟 - {PHASE_NAMES[self.engine.phase]}: {time_str}"
        )

    def _on_phase_completed(self, completed_phase):
        if completed_phase == Phase.FOCUS:
            duration = DURATIONS[(self.engine.mode, Phase.FOCUS)]
            self.db.record_session(duration, self.engine.mode.value)
            self._refresh_stats()
            self.tray_icon.showMessage(
                "专注完成！",
                "休息一下吧，做得不错！",
                QSystemTrayIcon.Information,
                5000,
            )
        elif completed_phase == Phase.SHORT_BREAK:
            self.tray_icon.showMessage(
                "休息结束",
                "准备好继续专注了吗？",
                QSystemTrayIcon.Information,
                5000,
            )
        elif completed_phase == Phase.LONG_BREAK:
            self.tray_icon.showMessage(
                "长休息结束",
                "精力恢复了，继续加油！",
                QSystemTrayIcon.Information,
                5000,
            )

    def _on_state_changed(self, is_running: bool):
        if is_running:
            self.start_btn.setText("暂停")
            self.start_btn.setStyleSheet(
                "background-color: #6C757D; color: white; border: none; "
                "border-radius: 8px; padding: 10px 20px; font-size: 13px; "
                "font-weight: bold; min-width: 80px;"
            )
            self.mode_combo.setEnabled(False)
            self.tray_toggle_action.setText("暂停")
        else:
            self.start_btn.setText("开始")
            color = PHASE_COLORS[self.engine.phase]
            self.start_btn.setStyleSheet(
                f"background-color: {color}; color: white; border: none; "
                "border-radius: 8px; padding: 10px 20px; font-size: 13px; "
                "font-weight: bold; min-width: 80px;"
            )
            self.mode_combo.setEnabled(True)
            self.tray_toggle_action.setText("开始")

    def _on_phase_changed(self, phase):
        self.progress_widget.set_phase(phase)
        if not self.engine.is_running:
            color = PHASE_COLORS[phase]
            self.start_btn.setStyleSheet(
                f"background-color: {color}; color: white; border: none; "
                "border-radius: 8px; padding: 10px 20px; font-size: 13px; "
                "font-weight: bold; min-width: 80px;"
            )

    def _refresh_stats(self):
        count, total_seconds = self.db.get_today_stats()
        self.count_label.setText(f"完成番茄数: {count}")
        total_minutes = total_seconds // 60
        if total_minutes >= 60:
            hours = total_minutes // 60
            mins = total_minutes % 60
            self.time_label.setText(f"专注总时长: {hours}小时{mins}分钟")
        else:
            self.time_label.setText(f"专注总时长: {total_minutes}分钟")

    def _show_window(self):
        self.showNormal()
        self.activateWindow()

    def _tray_activated(self, reason):
        if reason == QSystemTrayIcon.DoubleClick:
            self._show_window()

    def _quit_app(self):
        self.tray_icon.hide()
        QApplication.quit()

    def closeEvent(self, event):
        event.ignore()
        self.hide()
        self.tray_icon.showMessage(
            "番茄钟",
            "程序已最小化到系统托盘，双击图标恢复窗口。",
            QSystemTrayIcon.Information,
            2000,
        )
