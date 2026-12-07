import numpy as np


class AUVState:
    def __init__(self):
        self.position = np.array([10.0, -5.0, 0.0], dtype=float)
        self.velocity = np.zeros(3, dtype=float)
        self.heading = 0.0
        self.battery = 100.0
        self.signal_strength = 1.0
        self.speed = 0.0
        self.depth = 5.0
        self.mission_state = "Idle"
        self.waypoints = []
        self.path = [self.position.copy()]

    def update(self, dt: float):
        if self.waypoints:
            target = np.array(self.waypoints[0], dtype=float)
            delta = target - self.position
            distance = np.linalg.norm(delta)
            if distance > 0.2:
                direction = delta / distance
                desired_speed = 3.0
                self.velocity = direction * desired_speed
                self.position += self.velocity * dt
                self.speed = np.linalg.norm(self.velocity)
                self.depth = -self.position[1]
                self.heading = np.degrees(np.arctan2(direction[2], direction[0]))
                self.battery = max(0.0, self.battery - dt * 0.05)
                self.path.append(self.position.copy())
            else:
                self.waypoints.pop(0)
                if not self.waypoints:
                    self.mission_state = "Completed"
        else:
            self.velocity *= 0.98
            self.speed = np.linalg.norm(self.velocity)
            self.position += self.velocity * dt
            self.depth = -self.position[1]
            self.battery = max(0.0, self.battery - dt * 0.02)

    def add_waypoint(self, waypoint):
        self.waypoints.append(waypoint)
        self.mission_state = "Navigating"
