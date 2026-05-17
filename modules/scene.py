# Base class for every screen. The main loop calls handle_event / update /
# draw on whichever scene is active, and a scene swaps itself out by setting
# next_scene. This keeps one main loop instead of each module running its own.

from __future__ import annotations
import pygame


class Scene:
    def __init__(self, app):
        self.app = app
        self.next_scene = None
        self.quit_requested = False

    def handle_event(self, event):
        pass

    def update(self, dt):
        pass

    def draw(self, surface):
        pass

    def go_to(self, scene):
        self.next_scene = scene

    def request_quit(self):
        self.quit_requested = True
