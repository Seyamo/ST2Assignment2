# Reusable bits of UI: text drawing, a Button, and the top toolbar that every
# module screen shares.

import pygame
from modules import config

# fonts can only be made after pygame.font init, so build them on demand
_font_cache = {}


def get_font(size):
    if size not in _font_cache:
        _font_cache[size] = pygame.font.Font(config.FONT_NAME, size)
    return _font_cache[size]


def draw_text(surface, text, pos, size=config.FONT_BODY,
               color=config.TEXT, center=False):
    img = get_font(size).render(str(text), True, color)
    rect = img.get_rect()
    if center:
        rect.center = pos
    else:
        rect.topleft = pos
    surface.blit(img, rect)
    return rect


class Button:
    def __init__(self, rect, label, callback, size=config.FONT_BODY):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.callback = callback
        self.size = size
        self._hover = False

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            self._hover = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.callback()
                return True
        return False

    def draw(self, surface):
        fill = config.SURFACE_LIGHT if self._hover else config.SURFACE
        pygame.draw.rect(surface, fill, self.rect, border_radius=8)
        pygame.draw.rect(surface, config.ACCENT, self.rect, width=2,
                         border_radius=8)
        draw_text(surface, self.label, self.rect.center,
                  size=self.size, center=True)


class Toolbar:
    def __init__(self, title, on_back):
        self.title = title
        self.status = ""
        self.back_btn = Button(
            (config.WIDTH - 170, 15, 150, config.TOOLBAR_HEIGHT - 30),
            "< Menu", on_back, size=config.FONT_SMALL,
        )

    def set_status(self, text):
        self.status = text

    def handle_event(self, event):
        return self.back_btn.handle_event(event)

    def draw(self, surface):
        bar = pygame.Rect(0, 0, config.WIDTH, config.TOOLBAR_HEIGHT)
        pygame.draw.rect(surface, config.SURFACE, bar)
        pygame.draw.line(surface, config.ACCENT_DARK,
                         (0, config.TOOLBAR_HEIGHT),
                         (config.WIDTH, config.TOOLBAR_HEIGHT), 2)
        draw_text(surface, self.title, (config.PADDING, 12),
                  size=config.FONT_HEADING, color=config.ACCENT)
        if self.status:
            draw_text(surface, self.status,
                      (config.PADDING, config.TOOLBAR_HEIGHT - 26),
                      size=config.FONT_SMALL, color=config.TEXT_MUTED)
        self.back_btn.draw(surface)
