import numpy as np

class TraverseOptimizer:
    def __init__(self, a_star_solver, hazard_detector):
        self.a_star = a_star_solver
        self.hazard_detector = hazard_detector

    def optimize(self, start, goal, hazard_map):
        path = self.a_star.find_path(start, goal)

        safe_path = []
        for node in path:
            if self.hazard_detector.is_safe(node, hazard_map):
                safe_path.append(node)

        return self.smooth_path(safe_path)

    def smooth_path(self, path):
        if len(path) < 3:
            return path

        smoothed = [path[0]]
        for i in range(1, len(path)-1):
            if path[i] != path[i-1]:
                smoothed.append(path[i])
        smoothed.append(path[-1])

        return smoothed