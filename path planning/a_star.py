import heapq
import numpy as np

class AStar:
    def __init__(self, grid, cost_map):
        self.grid = grid
        self.cost_map = cost_map

    def heuristic(self, a, b):
        return abs(a[0]-b[0]) + abs(a[1]-b[1])

    def get_neighbors(self, node):
        x, y = node
        moves = [(1,0),(-1,0),(0,1),(0,-1)]
        for dx, dy in moves:
            nx, ny = x+dx, y+dy
            if 0 <= nx < self.grid.shape[0] and 0 <= ny < self.grid.shape[1]:
                yield (nx, ny)

    def find_path(self, start, goal):
        pq = []
        heapq.heappush(pq, (0, start))

        came_from = {}
        g_score = {start: 0}

        while pq:
            _, current = heapq.heappop(pq)

            if current == goal:
                return self.reconstruct(came_from, current)

            for neighbor in self.get_neighbors(current):
                tentative_g = g_score[current] + self.cost_map[neighbor]

                if neighbor not in g_score or tentative_g < g_score[neighbor]:
                    g_score[neighbor] = tentative_g
                    f_score = tentative_g + self.heuristic(neighbor, goal)
                    heapq.heappush(pq, (f_score, neighbor))
                    came_from[neighbor] = current

        return []

    def reconstruct(self, came_from, current):
        path = [current]
        while current in came_from:
            current = came_from[current]
            path.append(current)
        return path[::-1]