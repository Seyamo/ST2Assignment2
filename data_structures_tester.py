# Entry point - run this. One main loop drives whichever scene is active and
# handles the window close / quit cleanly.

import sys
import pygame

from modules import config
from modules.menu import MenuScene


class App:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((config.WIDTH, config.HEIGHT))
        pygame.display.set_caption(config.TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        self.scene = MenuScene(self)

    def run(self):
        while self.running:
            dt = self.clock.tick(config.FPS) / 1000.0  # seconds this frame

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                else:
                    self.scene.handle_event(event)

            self.scene.update(dt)

            if self.scene.quit_requested:
                self.running = False
            elif self.scene.next_scene is not None:
                self.scene = self.scene.next_scene

            self.scene.draw(self.screen)
            pygame.display.flip()

        pygame.quit()
        sys.exit(0)


def main():
    App().run()


if __name__ == "__main__":
    main()
