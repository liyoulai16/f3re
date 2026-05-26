from PyQt5.QtCore import QObject, QTimer, pyqtSignal

from .constants import Phase, Mode, DURATIONS, FOCUS_SESSIONS_BEFORE_LONG_BREAK


class TimerEngine(QObject):
    tick = pyqtSignal(int)
    phase_completed = pyqtSignal(object)
    state_changed = pyqtSignal(bool)
    phase_changed = pyqtSignal(object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._on_tick)

        self._mode = Mode.STANDARD
        self._phase = Phase.FOCUS
        self._focus_count = 0
        self._remaining = DURATIONS[(self._mode, self._phase)]
        self._running = False

    @property
    def mode(self) -> Mode:
        return self._mode

    @property
    def phase(self) -> Phase:
        return self._phase

    @property
    def remaining(self) -> int:
        return self._remaining

    @property
    def total_duration(self) -> int:
        return DURATIONS[(self._mode, self._phase)]

    @property
    def is_running(self) -> bool:
        return self._running

    def set_mode(self, mode: Mode):
        if self._running:
            return
        self._mode = mode
        self._phase = Phase.FOCUS
        self._focus_count = 0
        self._remaining = DURATIONS[(self._mode, self._phase)]
        self.phase_changed.emit(self._phase)
        self.tick.emit(self._remaining)

    def start(self):
        if not self._running:
            self._running = True
            self._timer.start()
            self.state_changed.emit(True)

    def pause(self):
        if self._running:
            self._running = False
            self._timer.stop()
            self.state_changed.emit(False)

    def reset(self):
        self._timer.stop()
        self._running = False
        self._remaining = DURATIONS[(self._mode, self._phase)]
        self.state_changed.emit(False)
        self.tick.emit(self._remaining)

    def skip(self):
        self._timer.stop()
        self._running = False
        self._advance_phase()
        self.state_changed.emit(False)
        self.tick.emit(self._remaining)

    def _on_tick(self):
        self._remaining -= 1
        self.tick.emit(self._remaining)
        if self._remaining <= 0:
            self._timer.stop()
            self._running = False
            completed_phase = self._phase
            self.state_changed.emit(False)
            self.phase_completed.emit(completed_phase)
            self._advance_phase()
            self.tick.emit(self._remaining)

    def _advance_phase(self):
        if self._phase == Phase.FOCUS:
            self._focus_count += 1
            if self._focus_count % FOCUS_SESSIONS_BEFORE_LONG_BREAK == 0:
                self._phase = Phase.LONG_BREAK
            else:
                self._phase = Phase.SHORT_BREAK
        else:
            self._phase = Phase.FOCUS

        self._remaining = DURATIONS[(self._mode, self._phase)]
        self.phase_changed.emit(self._phase)
