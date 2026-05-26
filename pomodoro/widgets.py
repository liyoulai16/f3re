from PyQt5.QtWidgets import QWidget, QSizePolicy
from PyQt5.QtCore import Qt, QRectF
from PyQt5.QtGui import QPainter, QPen, QColor, QFont

from .constants import PHASE_COLORS, PHASE_NAMES, Phase


class CircularProgressWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._progress = 0.0
        self._time_text = "25:00"
        self._phase = Phase.FOCUS
        self.setMinimumSize(180, 180)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def set_progress(self, progress: float):
        self._progress = max(0.0, min(1.0, progress))
        self.update()

    def set_time_text(self, text: str):
        self._time_text = text
        self.update()

    def set_phase(self, phase: Phase):
        self._phase = phase
        self.update()

    def heightForWidth(self, width):
        return width

    def hasHeightForWidth(self):
        return True

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        side = min(self.width(), self.height())
        margin = max(12, side * 0.07)
        pen_width = max(8, side * 0.045)

        rect = QRectF(
            (self.width() - side) / 2 + margin,
            (self.height() - side) / 2 + margin,
            side - 2 * margin,
            side - 2 * margin,
        )

        # Background track
        pen = QPen(QColor("#E0E0E0"), pen_width, Qt.SolidLine, Qt.RoundCap)
        painter.setPen(pen)
        painter.drawArc(rect.toRect(), 0, 360 * 16)

        # Progress arc
        phase_color = QColor(PHASE_COLORS[self._phase])
        pen.setColor(phase_color)
        painter.setPen(pen)
        start_angle = 90 * 16
        span_angle = -int(self._progress * 360 * 16)
        if span_angle != 0:
            painter.drawArc(rect.toRect(), start_angle, span_angle)

        # Adaptive font sizes based on widget size
        time_font_size = max(16, int(side * 0.14))
        label_font_size = max(10, int(side * 0.055))

        # Time text
        painter.setPen(QPen(QColor("#2C2C2C")))
        font = QFont("Segoe UI", time_font_size, QFont.Bold)
        painter.setFont(font)
        time_rect = QRectF(rect.x(), rect.y() - side * 0.04, rect.width(), rect.height())
        painter.drawText(time_rect.toRect(), Qt.AlignCenter, self._time_text)

        # Phase label
        painter.setPen(QPen(phase_color))
        font = QFont("Segoe UI", label_font_size)
        painter.setFont(font)
        label_rect = QRectF(rect.x(), rect.y() + side * 0.13, rect.width(), rect.height())
        painter.drawText(label_rect.toRect(), Qt.AlignCenter, PHASE_NAMES[self._phase])

        painter.end()
