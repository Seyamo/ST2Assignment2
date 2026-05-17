# Phase 3 screens: sub-menu plus graph traversal, heap event simulator and
# the DP grid puzzle.

import math
import pygame

from modules import config
from modules.scene import Scene
from modules.ui import Button, Toolbar, draw_text
from modules.graph import Graph, SAMPLE_GRAPH
from modules.heap import EventSimulator
from modules.dynamic_programming import (
    grid_path_counts, reconstruct_path, coin_change)

TRAVERSAL_DELAY = 0.45


class PuzzleVisualiserScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        from modules.menu import MenuScene
        self.toolbar = Toolbar("Phase 3 - Puzzle Challenges",
                               lambda: self.go_to(MenuScene(self.app)))
        self.toolbar.set_status("Pick a challenge.")
        labels = [
            ("Graph Traversal  (BFS / DFS, click start)",
             lambda: self.go_to(GraphScene(self.app))),
            ("Heap Event Simulator  (priority queue)",
             lambda: self.go_to(HeapScene(self.app))),
            ("DP Puzzle  (grid paths + coin change)",
             lambda: self.go_to(DPScene(self.app))),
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


class GraphScene(Scene):
    # node coords are placed by hand so the layout is stable
    POS = {
        "A": (250, 180), "B": (430, 140), "C": (250, 360),
        "D": (610, 110), "E": (470, 320), "F": (300, 500),
    }

    def __init__(self, app):
        super().__init__(app)
        self.toolbar = Toolbar(
            "Phase 3 - Graph Traversal",
            lambda: self.go_to(PuzzleVisualiserScene(self.app)))
        self.graph = Graph(SAMPLE_GRAPH)
        self.start = "A"
        self._gen = None
        self._frame = None
        self._timer = 0.0
        self._order = []
        self._mode = ""

        cx = config.WIDTH - 200
        self.buttons = [
            Button((cx, 95, 170, 46), "Run BFS",
                   lambda: self._run("BFS"), size=config.FONT_SMALL),
            Button((cx, 150, 170, 46), "Run DFS",
                   lambda: self._run("DFS"), size=config.FONT_SMALL),
            Button((cx, 205, 170, 46), "Reset",
                   self._reset, size=config.FONT_SMALL),
        ]
        self._set_status()

    def _run(self, mode):
        self._mode = mode
        gen = (self.graph.bfs(self.start) if mode == "BFS"
               else self.graph.dfs(self.start))
        self._gen = gen
        self._frame = None
        self._order = []
        self._timer = 0.0
        self._set_status(f"running {mode} from {self.start}")

    def _reset(self):
        self._gen = None
        self._frame = None
        self._order = []
        self._mode = ""
        self._set_status("reset - click a node to choose start")

    def _set_status(self, note=""):
        msg = (f"start = {self.start}  |  click a node to change start  |  "
               f"order: {self._order}")
        if note:
            msg += f"  |  {note}"
        self.toolbar.set_status(msg)

    def handle_event(self, event):
        if self.toolbar.handle_event(event):
            return
        for b in self.buttons:
            b.handle_event(event)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # clicking within ~28px of a node sets it as the start
            for name, (x, y) in self.POS.items():
                if (event.pos[0] - x) ** 2 + (event.pos[1] - y) ** 2 <= 28 ** 2:
                    self.start = name
                    self._reset()
                    self._set_status(f"start set to {name}")
                    break

    def update(self, dt):
        if self._gen is None:
            return
        self._timer += dt
        if self._timer < TRAVERSAL_DELAY:
            return
        self._timer = 0.0
        try:
            self._frame = next(self._gen)
            self._order = self._frame["order"]
            self._set_status()
        except StopIteration:
            self._gen = None
            self._set_status(f"{self._mode} complete")

    def draw(self, surface):
        surface.fill(config.BACKGROUND)
        visited = set(self._frame["visited"]) if self._frame else set()
        frontier = set(self._frame["frontier"]) if self._frame else set()
        current = self._frame["current"] if self._frame else None

        # draw each undirected edge once
        drawn = set()
        for u, nbrs in self.graph.adj.items():
            for v in nbrs:
                key = tuple(sorted((u, v)))
                if key in drawn:
                    continue
                drawn.add(key)
                pygame.draw.line(surface, config.EDGE,
                                 self.POS[u], self.POS[v], 2)

        for name, (x, y) in self.POS.items():
            if name == current:
                color = config.WARNING
            elif name in visited:
                color = config.SUCCESS
            elif name in frontier:
                color = config.ACCENT
            elif name == self.start:
                color = config.ACCENT_DARK
            else:
                color = config.NODE
            pygame.draw.circle(surface, color, (x, y), 28)
            pygame.draw.circle(surface, config.NODE_BORDER, (x, y), 28, 2)
            draw_text(surface, name, (x, y), size=config.FONT_BODY,
                      center=True)

        draw_text(surface, "Traversal order:",
                  (30, config.HEIGHT - 90), size=config.FONT_SMALL,
                  color=config.TEXT_MUTED)
        draw_text(surface, "  ->  ".join(self._order) or "(none yet)",
                  (30, config.HEIGHT - 62), size=config.FONT_BODY,
                  color=config.SUCCESS)

        for b in self.buttons:
            b.draw(surface)
        self.toolbar.draw(surface)


class HeapScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        self.toolbar = Toolbar(
            "Phase 3 - Heap Event Simulator",
            lambda: self.go_to(PuzzleVisualiserScene(self.app)))
        self.sim = EventSimulator()
        self._seed()
        self._last = None

        cx = config.WIDTH - 210
        self.buttons = [
            Button((cx, 95, 185, 46), "Process Next",
                   self._process, size=config.FONT_SMALL),
            Button((cx, 150, 185, 46), "Add Event",
                   self._add, size=config.FONT_SMALL),
            Button((cx, 205, 185, 46), "Reset",
                   self._reset, size=config.FONT_SMALL),
        ]
        self._extra_t = 9
        self._set_status()

    def _seed(self):
        self.sim = EventSimulator()
        for t, desc, pr in [
            (3, "Backup database", 1),
            (1, "Send daily report", 2),
            (5, "Rotate logs", 1),
            (2, "Health check", 3),
            (4, "Cache refresh", 2),
        ]:
            self.sim.schedule(t, desc, pr)

    def _process(self):
        ev = self.sim.process_next()
        self._last = ev
        if ev is None:
            self._set_status("no more events")
        else:
            self._set_status(f"processed t={ev.time}: {ev.description}")

    def _add(self):
        self.sim.schedule(self._extra_t, f"User task @t{self._extra_t}", 1)
        self._extra_t += 1
        self._set_status(f"added event at t={self._extra_t - 1}")

    def _reset(self):
        self._seed()
        self._last = None
        self._extra_t = 9
        self._set_status("simulator reset")

    def _set_status(self, note=""):
        msg = f"{self.sim.heap.size()} event(s) queued"
        if note:
            msg += f"  |  {note}"
        self.toolbar.set_status(msg)

    def handle_event(self, event):
        if self.toolbar.handle_event(event):
            return
        for b in self.buttons:
            b.handle_event(event)

    def draw(self, surface):
        surface.fill(config.BACKGROUND)
        arr = self.sim.heap.as_list()

        draw_text(surface, "Min-heap (ordered by event time):",
                  (30, config.TOOLBAR_HEIGHT + 15),
                  size=config.FONT_SMALL, color=config.TEXT_MUTED)
        # array index -> tree level/position
        for i, ev in enumerate(arr):
            level = int(math.floor(math.log2(i + 1)))
            idx_in_level = i - (2 ** level - 1)
            gap = (config.WIDTH - 230) // (2 ** level + 1)
            x = gap * (idx_in_level + 1)
            y = config.TOOLBAR_HEIGHT + 90 + level * 90
            if i > 0:
                p = (i - 1) // 2
                pl = int(math.floor(math.log2(p + 1)))
                pidx = p - (2 ** pl - 1)
                pgap = (config.WIDTH - 230) // (2 ** pl + 1)
                px = pgap * (pidx + 1)
                py = config.TOOLBAR_HEIGHT + 90 + pl * 90
                pygame.draw.line(surface, config.EDGE, (x, y), (px, py), 2)
            pygame.draw.circle(surface, config.NODE, (x, y), 26)
            pygame.draw.circle(surface, config.NODE_BORDER, (x, y), 26, 2)
            draw_text(surface, f"t{ev.time}", (x, y),
                      size=config.FONT_SMALL, center=True)

        ux = 30
        uy = config.HEIGHT - 200
        draw_text(surface, "Upcoming events (earliest first):",
                  (ux, uy), size=config.FONT_SMALL, color=config.ACCENT)
        for j, ev in enumerate(self.sim.upcoming()[:5]):
            draw_text(surface, f"  t={ev.time}  -  {ev.description}",
                      (ux, uy + 26 + j * 24), size=config.FONT_SMALL)

        if self._last is not None:
            draw_text(surface,
                      f"Processing: t={self._last.time} - "
                      f"{self._last.description}",
                      (ux, config.HEIGHT - 40),
                      size=config.FONT_BODY, color=config.SUCCESS)

        for b in self.buttons:
            b.draw(surface)
        self.toolbar.draw(surface)


class DPScene(Scene):
    ROWS, COLS = 6, 8
    CELL = 64

    def __init__(self, app):
        super().__init__(app)
        self.toolbar = Toolbar(
            "Phase 3 - DP Puzzle",
            lambda: self.go_to(PuzzleVisualiserScene(self.app)))
        self.grid = [[0] * self.COLS for _ in range(self.ROWS)]
        self.dp = grid_path_counts(self.grid)
        self.path = []
        self.show_path = False
        self.origin = (40, config.TOOLBAR_HEIGHT + 40)

        cx = config.WIDTH - 200
        self.buttons = [
            Button((cx, 95, 175, 44), "Show Path",
                   self._show_path, size=config.FONT_SMALL),
            Button((cx, 148, 175, 44), "Clear Obstacles",
                   self._clear, size=config.FONT_SMALL),
        ]
        self.coins = [1, 3, 4]
        self.coin_amount = 6
        self._recompute()

    def _recompute(self):
        self.dp = grid_path_counts(self.grid)
        if self.show_path:
            self.path = reconstruct_path(self.grid, self.dp)
        self._cc_best, self._cc_table = coin_change(self.coins,
                                                    self.coin_amount)
        total = self.dp[self.ROWS - 1][self.COLS - 1] if self.dp else 0
        self.toolbar.set_status(
            f"paths start->goal: {total}  |  click cells to toggle "
            f"obstacles  |  coin change({self.coins},{self.coin_amount}) "
            f"= {self._cc_best} coins")

    def _show_path(self):
        self.show_path = True
        self.path = reconstruct_path(self.grid, self.dp)
        self._recompute()

    def _clear(self):
        self.grid = [[0] * self.COLS for _ in range(self.ROWS)]
        self.show_path = False
        self.path = []
        self._recompute()

    def handle_event(self, event):
        if self.toolbar.handle_event(event):
            return
        for b in self.buttons:
            b.handle_event(event)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            ox, oy = self.origin
            c = (event.pos[0] - ox) // self.CELL
            r = (event.pos[1] - oy) // self.CELL
            if 0 <= r < self.ROWS and 0 <= c < self.COLS:
                # don't let start/goal be turned into obstacles
                if (r, c) not in ((0, 0),
                                  (self.ROWS - 1, self.COLS - 1)):
                    self.grid[r][c] ^= 1
                    self.show_path = False
                    self.path = []
                    self._recompute()

    def draw(self, surface):
        surface.fill(config.BACKGROUND)
        ox, oy = self.origin
        path_set = set(self.path)
        for r in range(self.ROWS):
            for c in range(self.COLS):
                rect = pygame.Rect(ox + c * self.CELL, oy + r * self.CELL,
                                   self.CELL - 3, self.CELL - 3)
                if self.grid[r][c] == 1:
                    color = config.DANGER
                elif (r, c) in path_set:
                    color = config.SUCCESS
                elif (r, c) == (0, 0):
                    color = config.ACCENT_DARK
                elif (r, c) == (self.ROWS - 1, self.COLS - 1):
                    color = config.ACCENT
                else:
                    color = config.SURFACE
                pygame.draw.rect(surface, color, rect, border_radius=4)
                if self.grid[r][c] == 0 and self.dp:
                    draw_text(surface, self.dp[r][c],
                              rect.center, size=config.FONT_SMALL,
                              center=True)

        cy = oy + self.ROWS * self.CELL + 24
        draw_text(surface, f"2nd DP problem - Coin change "
                            f"(coins {self.coins}, amount {self.coin_amount}):",
                  (ox, cy), size=config.FONT_SMALL, color=config.ACCENT)
        for a, v in enumerate(self._cc_table):
            cell = pygame.Rect(ox + a * 46, cy + 26, 42, 34)
            pygame.draw.rect(surface, config.SURFACE, cell, border_radius=4)
            txt = "inf" if v == float("inf") else str(v)
            draw_text(surface, txt, cell.center, size=config.FONT_SMALL,
                      center=True)
            draw_text(surface, f"{a}", (cell.centerx, cy + 64),
                      size=config.FONT_SMALL, color=config.TEXT_MUTED,
                      center=True)

        for b in self.buttons:
            b.draw(surface)
        self.toolbar.draw(surface)
