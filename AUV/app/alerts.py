from PyQt6.QtCore import QObject, pyqtSignal


class AlertManager(QObject):
    alert_triggered = pyqtSignal(str, str)  # level, message

    def __init__(self, parent=None):
        super().__init__(parent)

    def trigger(self, level: str, message: str):
        # levels: info, warning, critical
        self.alert_triggered.emit(level, message)
