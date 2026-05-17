# Min-heap (array-based) plus the event simulator for Phase 3.

from __future__ import annotations
from dataclasses import dataclass, field


class MinHeap:
    def __init__(self):
        self._h = []

    def _up(self, i):
        # bubble i up while it's smaller than its parent
        while i > 0:
            parent = (i - 1) // 2
            if self._h[i] < self._h[parent]:
                self._h[i], self._h[parent] = self._h[parent], self._h[i]
                i = parent
            else:
                break

    def _down(self, i):
        # sink i down while a child is smaller
        n = len(self._h)
        while True:
            left, right, smallest = 2 * i + 1, 2 * i + 2, i
            if left < n and self._h[left] < self._h[smallest]:
                smallest = left
            if right < n and self._h[right] < self._h[smallest]:
                smallest = right
            if smallest == i:
                break
            self._h[i], self._h[smallest] = self._h[smallest], self._h[i]
            i = smallest

    def insert(self, value):
        self._h.append(value)
        self._up(len(self._h) - 1)

    def extract_min(self):
        if not self._h:
            raise IndexError("extract_min from empty heap")
        root = self._h[0]
        last = self._h.pop()
        if self._h:
            self._h[0] = last
            self._down(0)
        return root

    def peek(self):
        if not self._h:
            raise IndexError("peek from empty heap")
        return self._h[0]

    def is_empty(self):
        return len(self._h) == 0

    def size(self):
        return len(self._h)

    def as_list(self):
        return list(self._h)

    def __repr__(self):
        return f"MinHeap({self._h})"


@dataclass(order=True)
class Event:
    # order=True lets the heap compare events directly by (time, priority);
    # description is excluded from the comparison
    time: float
    priority: int
    description: str = field(compare=False)


class EventSimulator:
    def __init__(self):
        self.heap = MinHeap()
        self.processed = []

    def schedule(self, time, description, priority=0):
        self.heap.insert(Event(time=time, priority=priority,
                               description=description))

    def upcoming(self):
        return sorted(self.heap.as_list())

    def process_next(self):
        if self.heap.is_empty():
            return None
        ev = self.heap.extract_min()
        self.processed.append(ev)
        return ev

    def is_empty(self):
        return self.heap.is_empty()
