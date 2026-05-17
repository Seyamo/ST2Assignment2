# Main menu - one button per phase plus Quit. Imports for each phase are done
# inside the launch functions so the menu still loads even if I'm mid-edit on
# a phase.

import pygame

from modules import config
from modules.scene import Scene
from modules.ui import Button, draw_text


class MenuScene(Scene):
    _coming_soon = ""

    def __init__(self, app):
        super().__init__(app)
        entries = [
            ("Phase 1  -  Data Structures", self._launch_data_structures),
            ("Phase 2  -  Algorithm Visualiser", self._launch_sorting),
            ("Phase 3  -  Puzzle Challenges", self._launch_puzzles),
            ("Quit", self.request_quit),
        ]
        self.buttons = []
        bw, bh, gap = 420, 56, 18
        total = len(entries) * bh + (len(entries) - 1) * gap
        y0 = (config.HEIGHT - total) // 2 + 40
        x = (config.WIDTH - bw) // 2
        for i, (lab, cb) in enumerate(entries):
            self.buttons.append(Button((x, y0 + i * (bh + gap), bw, bh),
                                        lab, cb))

    def _launch_data_structures(self):
        from modules.data_structures_visualiser import DataStructuresScene
        self.go_to(DataStructuresScene(self.app))

    def _launch_sorting(self):
        from modules.algorithm_visualiser import AlgorithmVisualiserScene
        self.go_to(AlgorithmVisualiserScene(self.app))

    def _launch_puzzles(self):
        from modules.puzzle_visualiser import PuzzleVisualiserScene
        self.go_to(PuzzleVisualiserScene(self.app))

    def handle_event(self, event):
        for b in self.buttons:
            b.handle_event(event)

    def draw(self, surface):
        surface.fill(config.BACKGROUND)
        draw_text(surface, config.TITLE, (config.WIDTH // 2, 90),
                  size=config.FONT_TITLE, color=config.ACCENT, center=True)
        draw_text(surface, "Interactive Data Structures & Algorithms",
                  (config.WIDTH // 2, 135),
                  size=config.FONT_BODY, color=config.TEXT_MUTED, center=True)
        for b in self.buttons:
            b.draw(surface)
        if self._coming_soon:
            draw_text(surface, self._coming_soon,
                      (config.WIDTH // 2, config.HEIGHT - 40),
                      size=config.FONT_SMALL, color=config.WARNING,
                      center=True)
