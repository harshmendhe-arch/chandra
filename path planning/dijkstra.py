import heapq
import numpy as np

def dijkstra(grid, cost_map, start):
    pq = [(0, start)]
    dist = {start: 0}
    visited = set()

    while pq:
        cost, node = heapq.heappop(pq)

        if node in visited:
            continue
        visited.add(node)

        x, y = node
        for dx, dy in [(1,0),(-1,0),(0,1),(0,-1)]:
            nx, ny = x + dx, y + dy

            if 0 <= nx < grid.shape[0] and 0 <= ny < grid.shape[1]:
                new_cost = cost + cost_map[nx, ny]

                if (nx, ny) not in dist or new_cost < dist[(nx, ny)]:
                    dist[(nx, ny)] = new_cost
                    heapq.heappush(pq, (new_cost, (nx, ny)))

    return dist