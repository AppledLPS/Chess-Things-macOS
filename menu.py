import random
import pygame

from settings import WINDOW_WIDTH, WINDOW_HEIGHT, lerp, lerp_color
from fonts import heavy, semibold
from locales import t

MENU_BUTTONS = {
    "play": pygame.Rect(350, 320, 500, 60),
    "bot": pygame.Rect(350, 400, 500, 60),
    "figures": pygame.Rect(350, 480, 500, 60),
    "settings": pygame.Rect(350, 560, 500, 60),
    "quit": pygame.Rect(350, 640, 500, 60)
}

ACTIVE_BUTTONS = ("play", "figures", "settings", "quit")

MENU_BG = (245, 243, 238)
TITLE_COLOR = (45, 42, 38)

ACTIVE_BG = (60, 55, 50)
ACTIVE_BG_HOVER = (38, 34, 30)
ACTIVE_BORDER = (255, 255, 255)
ACTIVE_BORDER_HOVER = (255, 255, 255)
ACTIVE_TEXT = (255, 255, 255)

DISABLED_BG = (225, 222, 215)
DISABLED_BORDER = (195, 190, 182)
DISABLED_TEXT = (150, 145, 138)

_particles = None
_particles_cache = {}

PARTICLE_COLORS = [
    (181, 136, 99),
    (120, 90, 65),
    (150, 115, 85),
    (210, 180, 150),
]

def _make_particles(random_y=False):
    radius = random.choice([10, 14, 18, 22, 26])
    return {
        "x": random.randint(0, WINDOW_WIDTH),
        "y": random.randint(0, WINDOW_HEIGHT) if random_y else WINDOW_HEIGHT + radius,
        "radius": radius,
        "speed": random.uniform(0.6, 2.2),
        "alpha": random.randint(30, 110),
        "color": random.choice(PARTICLE_COLORS),
    }

def _init_particles():
    global _particles
    _particles = [_make_particles(random_y=True) for _ in range(35)]

def _get_particle_surf(radius, color, alpha):
    alpha_level = (alpha // 10) * 10
    key = (radius, color, alpha_level)
    if key not in _particles_cache:
        padding = 2
        size = radius * 2 + padding * 2
        scale = 4
        big_size = size * scale
        big_surf = pygame.Surface((big_size, big_size), pygame.SRCALPHA)
        big_surf.fill((color[0], color[1], color[2], 0))
        pygame.draw.circle(big_surf, (color[0], color[1], color[2], alpha_level),
                           (big_size // 2, big_size // 2), radius * scale)
        _particles_cache[key] = pygame.transform.smoothscale(big_surf, (size, size))
    return _particles_cache[key]

def update_particles():
    if _particles is None:
        return
    for p in _particles:
        p["y"] -= p["speed"]
        if p["y"] < -p["radius"]:
            p.update(_make_particles(random_y=False))

def draw_particles(screen):
    if _particles is None:
        return
    for p in _particles:
        surf = _get_particle_surf(p["radius"], p["color"], p["alpha"])
        rect = surf.get_rect(center=(int(p["x"]), int(p["y"])))
        screen.blit(surf, rect)

def _generate_palette(light_color, dark_color):
    darker = (
        int(dark_color[0] * 0.7),
        int(dark_color[1] * 0.7),
        int(dark_color[2] * 0.7),
    )
    return [
        darker,
        dark_color,
        lerp_color(dark_color, light_color, 0.4),
        lerp_color(dark_color, light_color, 0.75),
    ]

def set_particle_palette(light_color, dark_color):
    global PARTICLE_COLORS
    new_palette = _generate_palette(light_color, dark_color)
    if new_palette == PARTICLE_COLORS:
        return
    PARTICLE_COLORS = new_palette
    _particles_cache.clear()
    if _particles is not None:
        for p in _particles:
            p["color"] = random.choice(PARTICLE_COLORS)

_fonts = None
_button_progress = {}

def _get_fonts():
    global _fonts
    if _fonts is None:
        title_font = heavy(80)
        menu_font = semibold(28)
        menu_hover_font = semibold(29)
        _fonts = (title_font, menu_font, menu_hover_font)
    return _fonts

def draw_menu(screen, settings):
    lang = settings["ui_language"]
    screen.fill(MENU_BG)

    if _particles is None:
        _init_particles()
    update_particles()
    draw_particles(screen)

    title_font, menu_font, menu_hover_font = _get_fonts()

    title_surf = title_font.render("Chess Things", True, TITLE_COLOR)
    title_rect = title_surf.get_rect(center=(WINDOW_WIDTH // 2, 180))
    screen.blit(title_surf, title_rect)

    mouse_pos = pygame.mouse.get_pos()

    for key, rect in MENU_BUTTONS.items():
        is_active = key in ACTIVE_BUTTONS
        is_hovered = is_active and rect.collidepoint(mouse_pos)\

        target = 1.0 if is_hovered else 0.0
        progress = _button_progress.get(key, 0.0)
        progress = lerp(progress, target, 0.3)
        if abs(progress - target) < 0.02:
            progress = target
        _button_progress[key] = progress

        if is_active:
            color = lerp_color(ACTIVE_BG, ACTIVE_BG_HOVER, progress)
            border = lerp_color(ACTIVE_BORDER, ACTIVE_BORDER_HOVER, progress)
            text_color = ACTIVE_TEXT
        else:
            color = DISABLED_BG
            border = DISABLED_BORDER
            text_color = DISABLED_TEXT

        inflate_amt = int(round(6 * progress))
        draw_rect = rect.inflate(inflate_amt, inflate_amt)

        if progress > 0.01:
            pull_x = (mouse_pos[0] - rect.centerx) / (rect.width / 2) * 5 * progress
            pull_y = (mouse_pos[1] - rect.centery) / (rect.height / 2) * 5 * progress
            draw_rect = draw_rect.move(int(round(pull_x)), int(round(pull_y)))

        pygame.draw.rect(screen, color, draw_rect, border_radius=10)
        pygame.draw.rect(screen, border, draw_rect, 2, border_radius=10)

        font_to_use = menu_hover_font if is_hovered else menu_font
        surf = font_to_use.render(t(f"menu_{key}", lang), True, text_color)
        trect = surf.get_rect(center=draw_rect.center)
        screen.blit(surf, trect)