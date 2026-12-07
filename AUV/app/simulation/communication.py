import math
import random
import time


class AcousticCommunication:
    def __init__(self):
        self.speed_of_sound = 1500.0
        self.initial_power = 1.0
        self.packet_loss_prob = 0.08
        self.noise_level = 0.1
        self.last_sent_time = None
        self.latency = 0.0
        self.status = "Connected"
        self.loss_events = 0
        self.recovery_time = None
        self.multipath_count = 2
        self.multipath_spread = 50.0

    def send_message(self, distance: float):
        self.last_sent_time = time.time()
        self.latency = distance / self.speed_of_sound
        self.status = "Connected"
        # model noise & packet loss influenced by distance
        loss_chance = self.packet_loss_prob + max(0.0, distance / 5000.0) * 0.05 + self.noise_level * 0.1
        if random.random() < loss_chance:
            self.status = "Packet Loss"
            self.loss_events += 1
            # recovery time proportional to latency and random jitter
            self.recovery_time = time.time() + self.latency * 2 + random.random() * 2.0
            return False
        # success; simulate small chance of delayed reception
        if random.random() < 0.1:
            self.status = "Delayed"
        else:
            self.status = "Connected"
        return True

    def get_signal_strength(self, distance: float):
        # basic inverse-square with noise floor and clipping
        power = self.initial_power / max(distance * distance, 1.0)
        # apply multipath constructive/destructive factor
        multipath = 1.0 + (random.random() - 0.5) * 0.2
        adjusted = power * multipath - self.noise_level * 0.1
        self.latency = distance / self.speed_of_sound
        self.signal_strength = max(0.0, min(1.0, adjusted))
        return self.signal_strength

    def get_status_text(self, distance: float):
        strength = self.get_signal_strength(distance)
        if strength > 0.75:
            return "Excellent"
        if strength > 0.5:
            return "Good"
        if strength > 0.3:
            return "Moderate"
        if strength > 0.15:
            return "Weak"
        return "Critical"

    def update(self, distance: float):
        self.get_signal_strength(distance)
        if self.status == "Packet Loss" and self.recovery_time is not None:
            if time.time() >= self.recovery_time:
                self.status = "Connected"
                self.recovery_time = None
                return "Communication Restored"
        if self.status == "Packet Loss":
            return "Waiting for valid command..."
        if self.signal_strength < 0.15:
            return "Weak Acoustic Signal Detected"
        return "Connected"
