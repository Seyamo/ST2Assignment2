# Graph for Phase 3, stored as an adjacency-list dict. BFS/DFS are generators
# so the screen can show them step by step.

from __future__ import annotations
from collections import deque


SAMPLE_GRAPH = {
    "A": ["B", "C"],
    "B": ["A", "D", "E"],
    "C": ["A", "F"],
    "D": ["B"],
    "E": ["B", "F"],
    "F": ["C", "E"],
}


class Graph:
    def __init__(self, adjacency=None):
        # copy the lists so callers can't mutate ours by reference
        self.adj = {k: list(v) for k, v in (adjacency or {}).items()}

    def add_edge(self, u, v):
        self.adj.setdefault(u, [])
        self.adj.setdefault(v, [])
        if v not in self.adj[u]:
            self.adj[u].append(v)
        if u not in self.adj[v]:
            self.adj[v].append(u)

    def nodes(self):
        return list(self.adj.keys())

    def bfs(self, start):
        if start not in self.adj:
            return
        visited = set()
        order = []
        q = deque([start])
        while q:
            current = q.popleft()
            if current in visited:
                continue
            visited.add(current)
            order.append(current)
            for nb in self.adj[current]:
                if nb not in visited:
                    q.append(nb)
            yield {
                "visited": list(order),
                "frontier": list(q),
                "current": current,
                "order": list(order),
            }

    def dfs(self, start):
        if start not in self.adj:
            return
        visited = set()
        order = []
        stack = [start]
        while stack:
            current = stack.pop()
            if current in visited:
                continue
            visited.add(current)
            order.append(current)
            # push reversed so the first neighbour gets visited first
            for nb in reversed(self.adj[current]):
                if nb not in visited:
                    stack.append(nb)
            yield {
                "visited": list(order),
                "frontier": list(stack),
                "current": current,
                "order": list(order),
            }

    @staticmethod
    def traversal_order(gen):
        order = []
        for frame in gen:
            order = frame["order"]
        return order
