from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QWidget,
    QInputDialog,
    QMessageBox,
)

class MainWindow(QWidget):
    def _on_waypoint_request(self, _wp=None):
        text, ok = QInputDialog.getText(
            self,
            "Add Waypoint",
            "Enter waypoint as x,y,z:"
        )

        if ok and text:
            try:
                parts = [float(p.strip()) for p in text.split(",")]

                if len(parts) >= 3:
                    wp = (
                        parts[0],
                        parts[1],
                        parts[2]
                    )
                    self.sim_manager.add_waypoint(wp)

                else:
                    self.sim_manager.add_waypoint(
                        (10.0, -5.0, 20.0)
                    )

            except Exception:
                self.sim_manager.add_waypoint(
                    (10.0, -5.0, 20.0)
                )

    def _on_export_requested(self):
        res = self.sim_manager.export_logs_csv()

        if res:
            self.event_log.append(
                f"Exported logs: {res}"
            )

    def _on_playback_requested(self):
        self.sim_manager.start_playback(
            speed=1.0
        )

    def _on_alert(
        self,
        level: str,
        message: str
    ):

        self.event_log.append(
            f"ALERT [{level.upper()}]: {message}"
        )

        if level.lower() in [
            "critical",
            "warning"
        ]:

            QMessageBox.warning(
                self,
                f"Alert: {level}",
                message
            )
