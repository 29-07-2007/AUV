import time
import numpy as np
from PyQt6.QtCore import QObject, pyqtSignal, QTimer
import os

from app.simulation.auv import AUVState
from app.simulation.communication import AcousticCommunication
from app.simulation.navigation import NavigationPlanner
from app.visualization.network_visualization import NetworkVisualization
from app.alerts import AlertManager


class SimulationManager(QObject):
    telemetry_updated = pyqtSignal(dict)
    event_logged = pyqtSignal(str)
    network_updated = pyqtSignal()
    wave_emitted = pyqtSignal(object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.auv = AUVState()
        self.comm = AcousticCommunication()
        self.nav = NavigationPlanner(self.auv.position.copy())
        self.netviz = NetworkVisualization()

        self.ship_position = np.array([-20.0, 20.0, 0.0], dtype=float)

        self._last_time = time.time()
        self._last_send_attempt = 0.0

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self._tick_interval_ms = 100
        self.timer.start(self._tick_interval_ms)

        self.last_transmission_time = None
        self._returning_home = False
        self.alerts = AlertManager()
        # record telemetry and events for export/playback
        self._telemetry_history = []
        self._event_history = []
        # define some static obstacles for simulation (x,y,z)
        self.obstacles = [
            (0.0, -10.0, 20.0),
            (30.0, -12.0, -10.0),
            (-10.0, -8.0, -30.0),
        ]
        self._playback_timer = QTimer(self)
        self._playback_timer.timeout.connect(self._playback_tick)
        self._playback_active = False
        self._playback_index = 0
        self._playback_event_index = 0
        self._playback_start_wall = None
        self._playback_origin_time = None
        self._playback_speed = 1.0
        # ensure logs directory
        self._logs_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), '..', 'logs')
        try:
            os.makedirs(self._logs_dir, exist_ok=True)
        except Exception:
            self._logs_dir = None

    def log_event(self, text: str):
        ts = time.strftime("[%H:%M:%S]")
        entry = f"{ts} {text}"
        self.event_logged.emit(entry)
        self._event_history.append((time.time(), text))
        # persist to file if possible
        if self._logs_dir:
            try:
                with open(os.path.join(self._logs_dir, 'events.log'), 'a', encoding='utf-8') as f:
                    f.write(entry + '\n')
            except Exception:
                pass

    def add_waypoint(self, wp):
        self.auv.add_waypoint(wp)
        self.log_event(f"Waypoint added: {wp}")

    def pause(self):
        self.timer.stop()
        self.log_event("Simulation Paused")

    def resume(self):
        if not self.timer.isActive():
            self.timer.start(self._tick_interval_ms)
        self.log_event("Simulation Resumed")

    def return_home(self):
        route = self.nav.shortest_route(self.auv.position)
        self.auv.waypoints = route
        self.log_event("Returning To Home Position")
        self._returning_home = True

    def export_logs_csv(self, filename_prefix='auv_log'):
        if not self._logs_dir:
            return None
        import csv
        base = os.path.join(self._logs_dir, filename_prefix)
        tel_file = base + '_telemetry.csv'
        ev_file = base + '_events.csv'
        try:
            with open(tel_file, 'w', newline='', encoding='utf-8') as tf:
                writer = csv.writer(tf)
                writer.writerow(['ts', 'x', 'y', 'z', 'depth', 'distance', 'speed', 'heading', 'battery', 'signal', 'comm_status', 'mission_state'])
                for ts, t in self._telemetry_history:
                    writer.writerow([ts, t['x'], t['y'], t['z'], t['depth'], t['distance'], t['speed'], t['heading'], t['battery'], t['signal'], t['comm_status'], t['mission_state']])
            with open(ev_file, 'w', newline='', encoding='utf-8') as ef:
                writer = csv.writer(ef)
                writer.writerow(['ts', 'event'])
                for ts, e in self._event_history:
                    writer.writerow([ts, e])
            self.log_event(f"Logs exported: {tel_file}, {ev_file}")
            return tel_file, ev_file
        except Exception as ex:
            self.log_event(f"Export failed: {ex}")
            return None

    def start_playback(self, speed=1.0):
        if not self._telemetry_history:
            self.log_event('No telemetry history to play back')
            return
        self._playback_speed = speed
        self._playback_index = 0
        self._playback_event_index = 0
        self._playback_origin_time = self._telemetry_history[0][0]
        self._playback_start_wall = time.time()
        self._playback_active = True
        self._playback_timer.start(50)
        self.log_event('Playback started')

    def stop_playback(self):
        if self._playback_active:
            self._playback_timer.stop()
            self._playback_active = False
            self.log_event('Playback stopped')

    def _playback_tick(self):
        if not self._playback_active:
            return
        now_wall = time.time()
        elapsed = (now_wall - self._playback_start_wall) * self._playback_speed
        target_time = self._playback_origin_time + elapsed
        # emit telemetry up to target_time
        while self._playback_index < len(self._telemetry_history) and self._telemetry_history[self._playback_index][0] <= target_time:
            _, telemetry = self._telemetry_history[self._playback_index]
            self.telemetry_updated.emit(telemetry)
            self._playback_index += 1
        # emit events
        while self._playback_event_index < len(self._event_history) and self._event_history[self._playback_event_index][0] <= target_time:
            _, ev = self._event_history[self._playback_event_index]
            self.event_logged.emit(ev)
            self._playback_event_index += 1
        # stop when done
        if self._playback_index >= len(self._telemetry_history) and self._playback_event_index >= len(self._event_history):
            self.stop_playback()

    def _tick(self):
        now = time.time()
        dt = now - self._last_time
        if dt <= 0:
            dt = 0.1
        self._last_time = now

        # update vehicle physics
        self.auv.update(dt)

        # compute distance to ship
        distance = np.linalg.norm(self.auv.position - self.ship_position)

        # obstacle detection and avoidance
        nearest, nearest_d = self.nav.check_obstacle_risk(self.auv.position, self.obstacles)
        if nearest is not None and nearest_d < 8.0:
            # trigger alert
            self.alerts.trigger('warning', 'Obstacle collision risk')
            self.log_event('Obstacle collision risk')
            # compute avoidance vector and add a temporary waypoint
            avoid_vec = self.nav.avoidance_vector(self.auv.position, nearest, safe_distance=10.0)
            temp_wp = (self.auv.position + avoid_vec).tolist()
            # insert temporary waypoint at front
            self.auv.waypoints.insert(0, temp_wp)

        # communication periodic send attempts
        if now - self._last_send_attempt > 2.0:
            self._last_send_attempt = now
            success = self.comm.send_message(distance)
            self.last_transmission_time = now
            if not success:
                self.log_event("Packet Loss Detected")
                self.netviz.update_link(packet_loss=True)
                # emit acoustic wave indicating packet loss (visualized differently)
                ev = {
                    "from": "Ship",
                    "to": "AUV",
                    "origin": self.ship_position.tolist(),
                    "time": now,
                    "loss": True,
                }
                self.wave_emitted.emit(ev)
                # when packet loss occurs, AUV enters waiting state and halts
                self.auv.mission_state = "Waiting"
                self.auv.velocity = np.zeros(3, dtype=float)
                # schedule retries: manager already retries periodically
            else:
                self.log_event("Command Sent")
                self.netviz.update_link(active=True)
                ev = {
                    "from": "Ship",
                    "to": "AUV",
                    "origin": self.ship_position.tolist(),
                    "time": now,
                    "loss": False,
                }
                # delay emission according to acoustic latency so visuals sync
                delay_ms = int(self.comm.latency * 1000)
                QTimer.singleShot(delay_ms, lambda ev=ev: self.wave_emitted.emit(ev))
                # upon successful send, if AUV was waiting, resume mission
                if self.auv.mission_state == "Waiting":
                    self.auv.mission_state = "Navigating" if self.auv.waypoints else "Idle"
                    self.log_event("Communication Restored")
                # schedule simple multipath echoes to visualize interference
                def emit_echo_with_params(offset, extra_delay_ms, strength_factor=0.6):
                    echo = ev.copy()
                    echo["origin"] = [ev["origin"][0] + offset[0], ev["origin"][1] + offset[1], ev["origin"][2] + offset[2]]
                    echo["time"] = time.time()
                    echo["loss"] = False
                    echo["strength"] = strength_factor
                    self.wave_emitted.emit(echo)

                # schedule a couple of echoes with increasing delay
                for k, off in enumerate([[5, -2, 3], [-8, -1, -6]]):
                    QTimer.singleShot(delay_ms + 120 + k * 160, lambda off=off, k=k: emit_echo_with_params(off, delay_ms + 120 + k * 160, strength_factor=0.6 - k * 0.2))

        # update communication status
        comm_msg = self.comm.update(distance)
        if comm_msg == "Communication Restored":
            # already handled restoration when send succeeded
            pass
        elif comm_msg == "Waiting for valid command...":
            # make sure AUV indicates waiting
            if self.auv.mission_state != "Waiting":
                self.auv.mission_state = "Waiting"
                self.auv.velocity = np.zeros(3, dtype=float)
                self.log_event("Waiting for valid command...")

        # emit telemetry
        telemetry = {
            "x": float(self.auv.position[0]),
            "y": float(self.auv.position[1]),
            "z": float(self.auv.position[2]),
            "depth": float(self.auv.depth),
            "distance": float(distance),
            "speed": float(self.auv.speed),
            "heading": float(self.auv.heading),
            "battery": float(self.auv.battery),
            "signal": self.comm.get_status_text(distance),
            "comm_status": self.comm.status,
            "mission_state": self.auv.mission_state,
        }
        self.telemetry_updated.emit(telemetry)
        self.network_updated.emit()
        # record telemetry snapshot
        self._telemetry_history.append((time.time(), telemetry))

        # if returning home and mission completed, dock below ship
        if self._returning_home and self.auv.mission_state == "Completed":
            # dock a few meters under ship
            dock_pos = self.ship_position + np.array([0.0, -5.0, 0.0])
            self.auv.position = dock_pos
            self.auv.velocity = np.zeros(3, dtype=float)
            self.auv.mission_state = "Docked"
            self.log_event("AUV Docked below ship")
            self._returning_home = False
