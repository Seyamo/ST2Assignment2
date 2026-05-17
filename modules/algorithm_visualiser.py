# Phase 2 screens: sub-menu plus linked list, BST and sorting visualisers.

import random
import pygame

from modules import config
from modules.scene import Scene
from modules.ui import Button, Toolbar, draw_text
from modules.linked_list import LinkedList
from modules.bst import BST
from modules.sorting import ALGORITHMS

STEP_DELAY = 0.05
LL_ANIM_DELAY = 0.35


class AlgorithmVisualiserScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        from modules.menu import MenuScene
        self.toolbar = Toolbar("Phase 2 - Algorithm Visualiser",
                               lambda: self.go_to(MenuScene(self.app)))
        self.toolbar.set_status("Pick a visualiser.")
        labels = [
            ("Linked List  (insert / reverse / edit)",
             lambda: self.go_to(LinkedListScene(self.app))),
            ("Binary Search Tree  (traverse / search / delete)",
             lambda: self.go_to(BSTScene(self.app))),
            ("Sorting  (selection / merge / bubble)",
             lambda: self.go_to(SortingScene(self.app))),
        ]
        self.buttons = []
        bw, bh, gap = 560, 60, 22
        total = len(labels) * bh + (len(labels) - 1) * gap
        y0 = config.TOOLBAR_HEIGHT + (config.HEIGHT - config.TOOLBAR_HEIGHT
                                      - total) // 2
        x = (config.WIDTH - bw) // 2
        for i, (lab, cb) in enumerate(labels):
            self.buttons.append(Button((x, y0 + i * (bh + gap), bw, bh),
                                        lab, cb))

    def handle_event(self, event):
        if self.toolbar.handle_event(event):
            return
        for b in self.buttons:
            b.handle_event(event)

    def draw(self, surface):
        surface.fill(config.BACKGROUND)
        for b in self.buttons:
            b.draw(surface)
        self.toolbar.draw(surface)


class LinkedListScene(Scene):
    # A append, I insert at pos, D delete, R reverse. TAB switches which input
    # box the typed digits go to.
    def __init__(self, app):
        super().__init__(app)
        self.toolbar = Toolbar(
            "Phase 2 - Linked List",
            lambda: self.go_to(AlgorithmVisualiserScene(self.app)))
        self.ll = LinkedList()
        for v in (10, 20, 30, 40):
            self.ll.append(v)
        self.typed = ""
        self.pos_typed = ""
        self.editing_pos = False
        self._snapshots = []
        self._snap_i = 0
        self._timer = 0.0
        self._display = self.ll.to_list()

        cx = config.WIDTH - 230
        self.buttons = [
            Button((cx, 95, 200, 44), "Append (A)", self._append,
                   size=config.FONT_SMALL),
            Button((cx, 147, 200, 44), "Insert@pos (I)", self._insert_pos,
                   size=config.FONT_SMALL),
            Button((cx, 199, 200, 44), "Delete (D)", self._delete,
                   size=config.FONT_SMALL),
            Button((cx, 251, 200, 44), "Reverse (R)", self._reverse,
                   size=config.FONT_SMALL),
        ]
        self._set_status()

    def _val(self):
        return int(self.typed) if self.typed.strip() else None

    def _append(self):
        if self._val() is not None:
            self.ll.append(self._val())
            self.typed = ""
            self._refresh("appended")

    def _insert_pos(self):
        if self._val() is not None and self.pos_typed.strip():
            self.ll.insert_at_position(int(self.pos_typed), self._val())
            self._refresh(f"inserted {self._val()} at pos {self.pos_typed}")
            self.typed = ""
            self.pos_typed = ""

    def _delete(self):
        if self._val() is not None:
            ok = self.ll.delete(self._val())
            self._refresh("deleted" if ok else "value not found")
            self.typed = ""

    def _reverse(self):
        self._snapshots = self.ll.reverse_snapshots()
        self._snap_i = 0
        self._timer = 0.0
        self._set_status("reversing...")

    def _refresh(self, note):
        self._display = self.ll.to_list()
        self._set_status(note)

    def _set_status(self, note=""):
        self.toolbar.set_status(
            f"value='{self.typed}' pos='{self.pos_typed}'  |  "
            f"A append / I insert@pos / D delete / R reverse"
            + (f"  |  {note}" if note else ""))

    def handle_event(self, event):
        if self.toolbar.handle_event(event):
            return
        for b in self.buttons:
            b.handle_event(event)
        if event.type == pygame.KEYDOWN:
            if event.unicode.isdigit():
                if self.editing_pos:
                    self.pos_typed += event.unicode
                else:
                    self.typed += event.unicode
            elif event.key == pygame.K_TAB:
                self.editing_pos = not self.editing_pos
            elif event.key == pygame.K_BACKSPACE:
                if self.editing_pos:
                    self.pos_typed = self.pos_typed[:-1]
                else:
                    self.typed = self.typed[:-1]
            elif event.key == pygame.K_a:
                self._append()
            elif event.key == pygame.K_i:
                self._insert_pos()
            elif event.key == pygame.K_d:
                self._delete()
            elif event.key == pygame.K_r:
                self._reverse()
            self._set_status()

    def update(self, dt):
        if self._snapshots:
            self._timer += dt
            if self._timer >= LL_ANIM_DELAY:
                self._timer = 0.0
                self._display = self._snapshots[self._snap_i]
                self._snap_i += 1
                if self._snap_i >= len(self._snapshots):
                    self._snapshots = []
                    self._set_status("reverse complete")

    def draw(self, surface):
        surface.fill(config.BACKGROUND)
        vals = self._display
        r = 30
        gap = 110
        total = max(0, len(vals) - 1) * gap
        x = (config.WIDTH - 230 - total) // 2 - 60
        y = config.HEIGHT // 2

        if not vals:
            draw_text(surface, "(empty list)", (x, y),
                      size=config.FONT_BODY, color=config.TEXT_MUTED)

        for i, v in enumerate(vals):
            cx = x + i * gap
            if i < len(vals) - 1:
                pygame.draw.line(surface, config.EDGE,
                                 (cx + r, y), (cx + gap - r, y), 3)
                pygame.draw.polygon(surface, config.EDGE, [
                    (cx + gap - r, y - 6), (cx + gap - r, y + 6),
                    (cx + gap - r + 10, y)])
            color = config.SUCCESS if i == 0 else config.NODE
            pygame.draw.circle(surface, color, (cx, y), r)
            pygame.draw.circle(surface, config.NODE_BORDER, (cx, y), r, 2)
            draw_text(surface, v, (cx, y), size=config.FONT_BODY,
                      center=True)
        if vals:
            draw_text(surface, "HEAD", (x, y - 55),
                      size=config.FONT_SMALL, color=config.SUCCESS,
                      center=True)
            draw_text(surface, "None", (x + (len(vals) - 1) * gap + 55, y),
                      size=config.FONT_SMALL, color=config.TEXT_MUTED,
                      center=True)

        bx = 30
        active = config.ACCENT
        idle = config.EDGE
        draw_text(surface, "value:", (bx, 100), size=config.FONT_SMALL)
        vb = pygame.Rect(bx + 70, 95, 110, 34)
        pygame.draw.rect(surface, config.SURFACE, vb, border_radius=5)
        pygame.draw.rect(surface, idle if self.editing_pos else active,
                         vb, 2, border_radius=5)
        draw_text(surface, self.typed or "_", (vb.x + 8, vb.y + 6),
                  size=config.FONT_SMALL)
        draw_text(surface, "pos:", (bx, 145), size=config.FONT_SMALL)
        pb = pygame.Rect(bx + 70, 140, 110, 34)
        pygame.draw.rect(surface, config.SURFACE, pb, border_radius=5)
        pygame.draw.rect(surface, active if self.editing_pos else idle,
                         pb, 2, border_radius=5)
        draw_text(surface, self.pos_typed or "_", (pb.x + 8, pb.y + 6),
                  size=config.FONT_SMALL)
        draw_text(surface, "(TAB switches field)", (bx, 182),
                  size=config.FONT_SMALL, color=config.TEXT_MUTED)

        for b in self.buttons:
            b.draw(surface)
        self.toolbar.draw(surface)


class BSTScene(Scene):
    # I insert, S search (highlights path), X delete.
    def __init__(self, app):
        super().__init__(app)
        self.toolbar = Toolbar(
            "Phase 2 - Binary Search Tree",
            lambda: self.go_to(AlgorithmVisualiserScene(self.app)))
        self.bst = BST()
        for v in (50, 30, 70, 20, 40, 60, 80):
            self.bst.insert(v)
        self.typed = ""
        self.traversal_label = ""
        self.traversal_seq = []
        self.search_path = []
        self.search_found = None
        self._positions = {}

        cx = config.WIDTH - 230
        self.buttons = [
            Button((cx, 95, 200, 40), "Insert (I)", self._insert,
                   size=config.FONT_SMALL),
            Button((cx, 142, 200, 40), "Search (S)", self._search,
                   size=config.FONT_SMALL),
            Button((cx, 189, 200, 40), "Delete (X)", self._delete,
                   size=config.FONT_SMALL),
            Button((cx, 236, 200, 40), "In-order", self._inorder,
                   size=config.FONT_SMALL),
            Button((cx, 283, 200, 40), "Pre-order", self._preorder,
                   size=config.FONT_SMALL),
            Button((cx, 330, 200, 40), "Post-order", self._postorder,
                   size=config.FONT_SMALL),
        ]
        self._set_status()

    def _val(self):
        return int(self.typed) if self.typed.strip() else None

    def _insert(self):
        if self._val() is not None:
            self.bst.insert(self._val())
            self._clear_highlights()
            self._set_status(f"inserted {self._val()}")
            self.typed = ""

    def _search(self):
        if self._val() is not None:
            found, path = self.bst.search(self._val())
            self.search_path = path
            self.search_found = found
            self._set_status(
                f"{'FOUND' if found else 'NOT found'} {self._val()} "
                f"- path: {path}")
            self.typed = ""

    def _delete(self):
        if self._val() is not None:
            self.bst.delete(self._val())
            self._clear_highlights()
            self._set_status(f"deleted {self._val()} (0/1/2-child handled)")
            self.typed = ""

    def _inorder(self):
        self.traversal_label = "In-order (L-Root-R)"
        self.traversal_seq = self.bst.inorder()
        self._set_status(f"{self.traversal_label}: {self.traversal_seq}")

    def _preorder(self):
        self.traversal_label = "Pre-order (Root-L-R)"
        self.traversal_seq = self.bst.preorder()
        self._set_status(f"{self.traversal_label}: {self.traversal_seq}")

    def _postorder(self):
        self.traversal_label = "Post-order (L-R-Root)"
        self.traversal_seq = self.bst.postorder()
        self._set_status(f"{self.traversal_label}: {self.traversal_seq}")

    def _clear_highlights(self):
        self.search_path = []
        self.search_found = None

    def _set_status(self, note=""):
        self.toolbar.set_status(
            f"value='{self.typed}'  |  I insert / S search / X delete"
            + (f"  |  {note}" if note else ""))

    def handle_event(self, event):
        if self.toolbar.handle_event(event):
            return
        for b in self.buttons:
            b.handle_event(event)
        if event.type == pygame.KEYDOWN:
            if event.unicode.isdigit():
                self.typed += event.unicode
            elif event.key == pygame.K_BACKSPACE:
                self.typed = self.typed[:-1]
            elif event.key == pygame.K_i:
                self._insert()
            elif event.key == pygame.K_s:
                self._search()
            elif event.key == pygame.K_x:
                self._delete()
            self._set_status()

    def _layout(self, node, lo, hi, depth):
        # x is the middle of this node's horizontal slice, y by depth
        if node is None:
            return
        x = (lo + hi) // 2
        y = config.TOOLBAR_HEIGHT + 70 + depth * 80
        self._positions[node.value] = (x, y)
        self._layout(node.left, lo, x, depth + 1)
        self._layout(node.right, x, hi, depth + 1)

    def draw(self, surface):
        surface.fill(config.BACKGROUND)
        self._positions = {}
        self._layout(self.bst.root, 30, config.WIDTH - 260, 0)

        def _edges(node):
            if node is None:
                return
            x, y = self._positions[node.value]
            for child in (node.left, node.right):
                if child is not None:
                    cx, cy = self._positions[child.value]
                    pygame.draw.line(surface, config.EDGE,
                                     (x, y), (cx, cy), 2)
            _edges(node.left)
            _edges(node.right)
        if self.bst.root is not None:
            _edges(self.bst.root)

        for val, (x, y) in self._positions.items():
            on_path = val in self.search_path
            if on_path and self.search_found and val == self.search_path[-1]:
                color = config.SUCCESS
            elif on_path:
                color = config.WARNING
            else:
                color = config.NODE
            pygame.draw.circle(surface, color, (x, y), 24)
            pygame.draw.circle(surface, config.NODE_BORDER, (x, y), 24, 2)
            draw_text(surface, val, (x, y), size=config.FONT_SMALL,
                      center=True)

        ib = pygame.Rect(30, 95, 150, 36)
        pygame.draw.rect(surface, config.SURFACE, ib, border_radius=5)
        pygame.draw.rect(surface, config.ACCENT, ib, 2, border_radius=5)
        draw_text(surface, self.typed or "_", (ib.x + 8, ib.y + 7),
                  size=config.FONT_BODY)
        if self.traversal_seq:
            draw_text(surface, self.traversal_label, (30, 150),
                      size=config.FONT_SMALL, color=config.ACCENT)
            draw_text(surface, str(self.traversal_seq), (30, 175),
                      size=config.FONT_SMALL, color=config.TEXT)

        for b in self.buttons:
            b.draw(surface)
        self.toolbar.draw(surface)


class SortingScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        self.toolbar = Toolbar(
            "Phase 2 - Sorting",
            lambda: self.go_to(AlgorithmVisualiserScene(self.app)))
        self.size = 35
        self._regen()
        self._gen = None
        self._frame = None
        self._timer = 0.0
        self._algo_name = ""

        cx = config.WIDTH - 200
        self.buttons = [
            Button((cx, 90, 170, 42), "Selection",
                   lambda: self._start("Selection"), size=config.FONT_SMALL),
            Button((cx, 140, 170, 42), "Merge",
                   lambda: self._start("Merge"), size=config.FONT_SMALL),
            Button((cx, 190, 170, 42), "Bubble",
                   lambda: self._start("Bubble"), size=config.FONT_SMALL),
            Button((cx, 250, 170, 42), "Reset / Shuffle",
                   self._reset, size=config.FONT_SMALL),
        ]
        self._set_status()

    def _regen(self):
        self.array = [random.randint(20, 360) for _ in range(self.size)]

    def _reset(self):
        self._gen = None
        self._frame = None
        self._algo_name = ""
        self._regen()
        self._set_status("array shuffled")

    def _start(self, name):
        self._algo_name = name
        self._gen = ALGORITHMS[name](self.array)
        self._frame = None
        self._timer = 0.0
        self._set_status(f"running {name} sort")

    def _set_status(self, note=""):
        base = "Pick an algorithm. Red = compare, green = write."
        if note:
            base += f"  |  {note}"
        self.toolbar.set_status(base)

    def handle_event(self, event):
        if self.toolbar.handle_event(event):
            return
        for b in self.buttons:
            b.handle_event(event)

    def update(self, dt):
        if self._gen is None:
            return
        self._timer += dt
        if self._timer < STEP_DELAY:
            return
        self._timer = 0.0
        try:
            self._frame = next(self._gen)
            if self._frame.get("note"):
                self._set_status(self._frame["note"])
        except StopIteration:
            self._gen = None

    def draw(self, surface):
        surface.fill(config.BACKGROUND)
        arr = self._frame["array"] if self._frame else self.array
        comp = set(self._frame["compare"]) if self._frame else set()
        swap = set(self._frame["swap"]) if self._frame else set()
        done = set(self._frame["sorted"]) if self._frame else set()

        area_w = config.WIDTH - 230
        bw = area_w // self.size
        base_y = config.HEIGHT - 60
        for i, val in enumerate(arr):
            if i in swap:
                color = config.SUCCESS
            elif i in comp:
                color = config.DANGER
            elif i in done:
                color = config.ACCENT
            else:
                color = config.NODE
            rect = pygame.Rect(20 + i * bw, base_y - val, bw - 2, val)
            pygame.draw.rect(surface, color, rect)

        if self._algo_name:
            draw_text(surface, f"Algorithm: {self._algo_name}",
                      (20, config.TOOLBAR_HEIGHT + 15),
                      size=config.FONT_BODY, color=config.ACCENT)
        for b in self.buttons:
            b.draw(surface)
        self.toolbar.draw(surface)
