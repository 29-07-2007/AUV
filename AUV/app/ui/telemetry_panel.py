from PyQt6.QtWidgets import QFormLayout, QLabel, QVBoxLayout, QWidget


class TelemetryPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()
        self.x_label = QLabel("0.0")
        self.y_label = QLabel("0.0")
        self.z_label = QLabel("0.0")
        self.depth_label = QLabel("0.0")
        self.distance_label = QLabel("0.0")
        self.speed_label = QLabel("0.0")
        self.heading_label = QLabel("0.0")
        self.battery_label = QLabel("100%")
        self.signal_label = QLabel("Excellent")
        self.comm_status_label = QLabel("Connected")
        self.mission_state_label = QLabel("Idle")

        form.addRow("X", self.x_label)
        form.addRow("Y", self.y_label)
        form.addRow("Z", self.z_label)
        form.addRow("Depth", self.depth_label)
        form.addRow("Distance", self.distance_label)
        form.addRow("Speed", self.speed_label)
        form.addRow("Heading", self.heading_label)
        form.addRow("Battery", self.battery_label)
        form.addRow("Signal", self.signal_label)
        form.addRow("Communication", self.comm_status_label)
        form.addRow("Mission", self.mission_state_label)

        layout.addLayout(form)
        layout.addStretch(1)
