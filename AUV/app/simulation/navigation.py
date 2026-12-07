import numpy as np


class NavigationPlanner:
    def __init__(self, home_position):
        self.home_position = np.array(home_position, dtype=float)
        self.obstacles = []

    def shortest_route(self, current_position):
        return [self.home_position.tolist()]

    def check_obstacle_risk(self, position, obstacles):
        nearest = None
        nearest_d = float('inf')
        for obstacle in obstacles:
            distance = np.linalg.norm(np.array(obstacle) - np.array(position))
            if distance < nearest_d:
                nearest_d = distance
                nearest = obstacle
        return (nearest, nearest_d) if nearest is not None else (None, None)

    def avoidance_vector(self, position, obstacle, safe_distance=6.0):
        # return a small offset vector to avoid obstacle
        if obstacle is None:
            return np.zeros(3)
        pos = np.array(position)
        obs = np.array(obstacle)
        dir_vec = pos - obs
        d = np.linalg.norm(dir_vec)
        if d == 0:
            return np.array([safe_distance, 0.0, 0.0])
        return (dir_vec / d) * safe_distance
