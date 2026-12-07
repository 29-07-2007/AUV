from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)


class ControlPanel(QWidget):
    add_waypoint_requested = pyqtSignal(tuple)
    export_requested = pyqtSignal()
    playback_requested = pyqtSignal()
    stop_playback_requested = pyqtSignal()
    def __init__(self, parent=None):
        super().__init__(parent)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        mission_group = QGroupBox("Mission Controls")
        mission_layout = QFormLayout()
        self.start_button = QPushButton("Start Mission")
        self.pause_button = QPushButton("Pause Mission")
        self.rth_button = QPushButton("Return Home")
        mission_layout.addRow("Start / Pause", self.start_button)
        mission_layout.addRow("Return Home", self.rth_button)
        mission_group.setLayout(mission_layout)

        waypoint_group = QGroupBox("Waypoint Controls")
        waypoint_layout = QFormLayout()
        self.waypoint_count = QSpinBox()
        self.waypoint_count.setMinimum(1)
        self.waypoint_count.setMaximum(10)
        self.add_waypoint_button = QPushButton("Add Waypoint")
        self.add_waypoint_button.clicked.connect(self._on_add_waypoint)
        self.export_button = QPushButton("Export Logs")
        self.export_button.clicked.connect(lambda: self.export_requested.emit())
        self.play_button = QPushButton("Play Log")
        self.play_button.clicked.connect(lambda: self.playback_requested.emit())
        self.stop_play_button = QPushButton("Stop Playback")
        self.stop_play_button.clicked.connect(lambda: self.stop_playback_requested.emit())
        waypoint_layout.addRow("Waypoint Count", self.waypoint_count)
        waypoint_layout.addRow(self.add_waypoint_button)
        waypoint_layout.addRow(self.export_button)
        waypoint_layout.addRow(self.play_button)
        waypoint_layout.addRow(self.stop_play_button)
        waypoint_group.setLayout(waypoint_layout)

        simulation_group = QGroupBox("Simulation Controls")
        simulation_layout = QFormLayout()
        self.camera_mode_label = QLabel("Camera: Orbit")
        self.reset_button = QPushButton("Reset Simulation")
        simulation_layout.addRow(self.camera_mode_label)
        simulation_layout.addRow(self.reset_button)
        simulation_group.setLayout(simulation_layout)

        layout.addWidget(mission_group)
        layout.addWidget(waypoint_group)
        layout.addWidget(simulation_group)
        layout.addStretch(1)

    def _on_add_waypoint(self):
        # emit a simple default waypoint for now
        # In future this should open a dialog to pick coords
        wp = (10.0, -5.0, 20.0)
        self.add_waypoint_requested.emit(wp)
