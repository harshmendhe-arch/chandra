import numpy as np

class HazardDetector:
    def __init__(self, threshold=0.7):
        self.threshold = threshold

    def detect(self, terrain_map):
        hazards = np.zeros_like(terrain_map)

        for i in range(terrain_map.shape[0]):
            for j in range(terrain_map.shape[1]):
                if terrain_map[i, j] > self.threshold:
                    hazards[i, j] = 1

        return hazards

    def is_safe(self, node, hazard_map):
        x, y = node
        return hazard_map[x, y] == 0