# Singly linked list for Phase 2. Kept the logic separate from the drawing so
# the tests can hit it directly.

from __future__ import annotations


class Node:
    def __init__(self, value):
        self.value = value
        self.next = None


class LinkedList:
    def __init__(self):
        self.head = None

    def append(self, value):
        if not self.head:
            self.head = Node(value)
            return
        current = self.head
        while current.next:
            current = current.next
        current.next = Node(value)

    def delete(self, value):
        current = self.head
        prev = None
        while current:
            if current.value == value:
                if prev:
                    prev.next = current.next
                else:
                    self.head = current.next
                return True
            prev = current
            current = current.next
        return False

    def to_list(self):
        elems = []
        current = self.head
        while current:
            elems.append(current.value)
            current = current.next
        return elems

    def insert_at_position(self, pos, value):
        # clamp like list.insert: pos<=0 -> head, pos>=len -> tail
        if pos <= 0 or self.head is None:
            new = Node(value)
            new.next = self.head
            self.head = new
            return
        prev = self.head
        idx = 0
        while prev.next is not None and idx < pos - 1:
            prev = prev.next
            idx += 1
        new = Node(value)
        new.next = prev.next
        prev.next = new

    def reverse(self):
        # standard 3-pointer reverse, O(n) and O(1) extra space
        prev = None
        current = self.head
        while current is not None:
            nxt = current.next
            current.next = prev
            prev = current
            current = nxt
        self.head = prev

    def reverse_snapshots(self):
        # same reverse but records the list after each pointer flip so the
        # visualiser can animate it. kept separate so reverse() stays O(n).
        snapshots = [self.to_list()]
        prev = None
        current = self.head
        while current is not None:
            nxt = current.next
            current.next = prev
            prev = current
            current = nxt
            self.head = prev
            snapshots.append(self.to_list())
        self.head = prev
        return snapshots

    def __len__(self):
        return len(self.to_list())

    def __repr__(self):
        return f"LinkedList({self.to_list()})"
