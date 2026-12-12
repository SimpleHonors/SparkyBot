"""Drives a QProgressBar + status QLabel from ReportProgress.

The bar changes only on real progress events. A one-second timer refreshes
the elapsed clocks in the label text; it never moves the bar.
"""
import time

from PySide6.QtCore import QObject, QTimer

from core.raid_report_progress import SCALE, ReportProgress


class ReportProgressView(QObject):
    def __init__(self, bar, label, parent=None):
        super().__init__(parent)
        self._bar, self._label, self._model = bar, label, None
        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._refresh_text)

    def start(self, fights: int, ai_enabled: bool):
        self._model = ReportProgress(fights, ai_enabled, time.monotonic())
        self._bar.setRange(0, SCALE)
        self._bar.setValue(0)
        self._bar.setFormat("%p%")
        self._refresh_text()
        self._timer.start()

    def update(self, stage: str, current: int, total: int):
        if self._model is None:
            return
        self._bar.setValue(self._model.update(stage, current, total, time.monotonic()))
        self._refresh_text()

    def stop(self):
        """Stop the clock; the caller then shows the final or error text."""
        self._timer.stop()
        self._model = None

    def _refresh_text(self):
        if self._model is not None:
            self._label.setText(self._model.message(time.monotonic()))
