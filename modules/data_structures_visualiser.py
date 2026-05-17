# Phase 1 screens: a sub-menu plus linear search, stack and queue visualisers.
# Animations are driven off dt in update() so nothing blocks the main loop.

import random
import pygame

from modules import config
from modules.scene import Scene
from modules.ui import Button, Toolbar, draw_text
from modules.stack import Stack
from modules.queue import Queue

SLIDE_DURATION = 0.28
SEARCH_STEP_DELAY = 0.45


class DataStructuresScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        from modules.menu import MenuScene
        self.toolbar = Toolbar("Phase 1 - Data Structures",
                               lambda: self.go_to(MenuScene(self.app)))
        self.toolbar.set_status("Pick a visualiser.")

        labels = [
            ("Linear Search Visualiser",
             lambda: self.go_to(LinearSearchScene(self.app))),
            ("Stack Visualiser (LIFO)",
             lambda: self.go_to(StackQueueScene(self.app, mode="stack"))),
            ("Queue Visualiser (FIFO)",
             lambda: self.go_to(StackQueueScene(self.app, mode="queue"))),
        ]
        self.buttons = []
        bw, bh, gap = 420, 60, 22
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


class LinearSearchScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        from modules.menu import MenuScene
        self.toolbar = Toolbar(
            "Phase 1 - Linear Search",
            lambda: self.go_to(DataStructuresScene(self.app)))

        self.array = [5, 3, 9, 1, 7, 4, 8, 2, 6, 0]
        self.pending_targets = []   # lets me queue several searches in a row
        self.typed = ""
        self.index = None
        self.comparisons = 0
        self.found_index = None
        self.active_target = None
        self._timer = 0.0
        self._searching = False
        self._set_status()

    def handle_event(self, event):
        if self.toolbar.handle_event(event):
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                self._enqueue_typed()
            elif event.key == pygame.K_BACKSPACE:
                self.typed = self.typed[:-1]
            elif event.unicode.isdigit():
                self.typed += event.unicode

    def _enqueue_typed(self):
        if self.typed.strip() == "":
            return
        self.pending_targets.append(int(self.typed))
        self.typed = ""
        self._set_status()

    def update(self, dt):
        # start the next queued search if we're idle
        if not self._searching and self.pending_targets:
            self.active_target = self.pending_targets.pop(0)
            self.index = 0
            self.comparisons = 0
            self.found_index = None
            self._searching = True
            self._timer = 0.0
            self._set_status()
            return

        if not self._searching:
            return

        # one comparison every SEARCH_STEP_DELAY so it's watchable
        self._timer += dt
        if self._timer < SEARCH_STEP_DELAY:
            return
        self._timer = 0.0

        if self.index >= len(self.array):
            self.found_index = -1
            self._searching = False
            self._set_status()
            return

        self.comparisons += 1
        if self.array[self.index] == self.active_target:
            self.found_index = self.index
            self._searching = False
            self._set_status()
        else:
            self.index += 1

    def _set_status(self):
        if self._searching:
            msg = (f"Searching for {self.active_target} | "
                   f"comparisons: {self.comparisons}")
        elif self.found_index is None:
            msg = "Type a number, ENTER to queue a search."
        elif self.found_index == -1:
            msg = (f"{self.active_target} NOT found "
                   f"(after {self.comparisons} comparisons).")
        else:
            msg = (f"Found {self.active_target} at index "
                   f"{self.found_index} (in {self.comparisons} comparisons).")
        if self.pending_targets:
            msg += f"  |  queued: {self.pending_targets}"
        self.toolbar.set_status(msg)

    def draw(self, surface):
        surface.fill(config.BACKGROUND)
        n = len(self.array)
        cw = 78
        total_w = n * cw
        x0 = (config.WIDTH - total_w) // 2
        y = 280
        for i, val in enumerate(self.array):
            rect = pygame.Rect(x0 + i * cw, y, cw - 8, 78)
            if self._searching and i == self.index:
                color = config.WARNING
            elif self.found_index == i:
                color = config.SUCCESS
            else:
                color = config.NODE
            pygame.draw.rect(surface, color, rect, border_radius=6)
            pygame.draw.rect(surface, config.NODE_BORDER, rect,
                             width=2, border_radius=6)
            draw_text(surface, val, rect.center,
                      size=config.FONT_HEADING, center=True)
            draw_text(surface, f"[{i}]", (rect.centerx, y + 96),
                      size=config.FONT_SMALL, color=config.TEXT_MUTED,
                      center=True)

        draw_text(surface, "Target to search:",
                  (x0, y - 90), size=config.FONT_BODY)
        box = pygame.Rect(x0, y - 58, 220, 42)
        pygame.draw.rect(surface, config.SURFACE, box, border_radius=6)
        pygame.draw.rect(surface, config.ACCENT, box, width=2,
                         border_radius=6)
        draw_text(surface, self.typed or "_", (box.x + 12, box.y + 8),
                  size=config.FONT_BODY)

        draw_text(surface, f"Comparisons (current search): {self.comparisons}",
                  (x0, y + 150), size=config.FONT_BODY, color=config.ACCENT)
        self.toolbar.draw(surface)


class _Block:
    # one value block that slides from start_y to target_y
    __slots__ = ("value", "x", "y", "target_y", "start_y", "t", "leaving")

    def __init__(self, value, x, start_y, target_y):
        self.value = value
        self.x = x
        self.y = start_y
        self.start_y = start_y
        self.target_y = target_y
        self.t = 0.0
        self.leaving = False

    def retarget(self, new_target_y):
        self.start_y = self.y
        self.target_y = new_target_y
        self.t = 0.0

    def update(self, dt):
        if self.t < 1.0:
            self.t = min(1.0, self.t + dt / SLIDE_DURATION)
            e = 1 - (1 - self.t) ** 3   # ease-out so it doesn't stop abruptly
            self.y = self.start_y + (self.target_y - self.start_y) * e
        return self.t >= 1.0


class StackQueueScene(Scene):
    BLOCK_W, BLOCK_H, GAP = 220, 46, 8

    def __init__(self, app, mode="stack"):
        super().__init__(app)
        from modules.menu import MenuScene
        self.mode = mode
        title = ("Phase 1 - Stack (LIFO)" if mode == "stack"
                 else "Phase 1 - Queue (FIFO)")
        self.toolbar = Toolbar(
            title, lambda: self.go_to(DataStructuresScene(self.app)))

        self.struct = Stack() if mode == "stack" else Queue()
        self.blocks = []
        self.counter = 1
        self._removing = None
        self._set_status()

        cx = config.WIDTH - 250
        if mode == "stack":
            self.buttons = [
                Button((cx, 120, 200, 50), "Push",
                       self._insert, size=config.FONT_BODY),
                Button((cx, 185, 200, 50), "Pop",
                       self._remove, size=config.FONT_BODY),
            ]
        else:
            self.buttons = [
                Button((cx, 120, 200, 50), "Enqueue",
                       self._insert, size=config.FONT_BODY),
                Button((cx, 185, 200, 50), "Dequeue",
                       self._remove, size=config.FONT_BODY),
            ]

    def _base_y(self):
        return config.HEIGHT - self.BLOCK_H - 130

    def _slot_y(self, slot_from_base):
        return self._base_y() - slot_from_base * (self.BLOCK_H + self.GAP)

    def _slot_x(self):
        return (config.WIDTH - 250 - self.BLOCK_W) // 2 + 40

    def _insert(self):
        if self._removing is not None:   # don't add mid-animation
            return
        val = self.counter
        self.counter += 1
        if self.mode == "stack":
            self.struct.push(val)
            slot = self.struct.size() - 1
        else:
            self.struct.enqueue(val)
            slot = self.struct.size() - 1
        x = self._slot_x()
        self.blocks.append(_Block(val, x, -self.BLOCK_H, self._slot_y(slot)))
        self._set_status()

    def _remove(self):
        if self._removing is not None or self.struct.is_empty():
            return
        if self.mode == "stack":
            self.struct.pop()
            leaving = self.blocks.pop()      # top of stack
        else:
            self.struct.dequeue()
            leaving = self.blocks.pop(0)     # front of queue
        leaving.leaving = True
        leaving.retarget(-self.BLOCK_H)
        self._removing = leaving
        self._set_status()

    def handle_event(self, event):
        if self.toolbar.handle_event(event):
            return
        for b in self.buttons:
            b.handle_event(event)
        # keyboard shortcuts kept alongside the buttons
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                self._insert()
            elif event.key == pygame.K_BACKSPACE:
                self._remove()

    def update(self, dt):
        if self._removing is not None:
            done = self._removing.update(dt)
            if done:
                self._removing = None
                # slide everything down into its new slot
                for slot, blk in enumerate(self.blocks):
                    blk.retarget(self._slot_y(slot))
        for blk in self.blocks:
            blk.update(dt)

    def _set_status(self):
        op = ("SPACE push / BACKSPACE pop" if self.mode == "stack"
              else "SPACE enqueue / BACKSPACE dequeue")
        self.toolbar.set_status(
            f"size={self.struct.size()}  |  use the buttons, or {op}")

    def draw(self, surface):
        surface.fill(config.BACKGROUND)
        sx = self._slot_x()
        anchor = ("TOP  -  push / pop here" if self.mode == "stack"
                  else "FRONT  -  next to dequeue")
        draw_text(surface, anchor, (sx + self.BLOCK_W // 2, 110),
                  size=config.FONT_BODY, color=config.WARNING, center=True)
        draw_text(surface,
                  "BACK - last enqueued" if self.mode == "queue" else
                  "BASE - bottom of stack",
                  (sx + self.BLOCK_W // 2, self._base_y() + self.BLOCK_H + 24),
                  size=config.FONT_SMALL, color=config.TEXT_MUTED,
                  center=True)

        base_line_y = self._base_y() + self.BLOCK_H + 6
        pygame.draw.line(surface, config.EDGE,
                         (sx - 20, base_line_y),
                         (sx + self.BLOCK_W + 20, base_line_y), 3)

        for blk in self.blocks:
            self._draw_block(surface, blk, config.NODE)
        if self._removing is not None:
            self._draw_block(surface, self._removing, config.DANGER)

        for b in self.buttons:
            b.draw(surface)
        self.toolbar.draw(surface)

    def _draw_block(self, surface, blk, color):
        rect = pygame.Rect(int(blk.x), int(blk.y),
                            self.BLOCK_W, self.BLOCK_H)
        pygame.draw.rect(surface, color, rect, border_radius=6)
        pygame.draw.rect(surface, config.NODE_BORDER, rect,
                         width=2, border_radius=6)
        draw_text(surface, blk.value, rect.center,
                  size=config.FONT_BODY, center=True)
