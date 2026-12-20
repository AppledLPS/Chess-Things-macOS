import pygame

from settings import WINDOW_WIDTH, WINDOW_HEIGHT
from menu import (
    MENU_BG, TITLE_COLOR,
    ACTIVE_BG, ACTIVE_BG_HOVER, ACTIVE_BORDER, ACTIVE_BORDER_HOVER, ACTIVE_TEXT,
    update_particles, draw_particles,
)
from fonts import heavy, semibold

DEFAULT_SETTINGS = {
    "show_coords": True,
    "show_hints": True,
    "show_last_move": True,
    "show_check_lines": True,
    "board_theme": "classic",
}

BOARD_THEMES = {
    "classic": {"name": "Классика", "light": (240, 217, 181), "dark": (181, 136, 99)},
    "green": {"name": "Зеленая", "light": (238, 238, 210), "dark": (118, 150, 86)},
    "blue": {"name": "Синяя", "light": (222, 227, 230), "dark": (140, 162, 173)},
}

TOGGLE_OPTIONS = [
    ("show_coords", "Координаты доски"),
    ("show_hints", "Подказки ходов"),
    ("show_last_move", "Подсветка последнего хода"),
    ("show_check_lines", "Линии шаха")
]

_fonts = None

def _get_fonts():
    global _fonts
    if _fonts is None:
        title_font = heavy(64)
        item_font = semibold(28)
        btn_font = semibold(24)
        _fonts = (title_font, item_font, btn_font)
    return _fonts

ROW_START_Y = 200
ROW_STEP = 70
ROW_X_LABEL = 280
ROW_X_BTN = 760
BTN_W = 200
BTN_H = 48

BACK_RECT = pygame.Rect(450, 700, 300, 55)

def _option_rect(index):
    return pygame.Rect(ROW_X_BTN, ROW_START_Y + index * ROW_STEP, BTN_W, BTN_H)

def draw_setting(screen, settings):
    screen.fill(MENU_BG)
    update_particles()
    draw_particles(screen)

    title_font, item_font, btn_font = _get_fonts()
    title = title_font.render("Настройки", True, TITLE_COLOR)
    title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, 100))
    screen.blit(title, title_rect)

    mouse_pos = pygame.mouse.get_pos()

    for i, (key, label) in enumerate(TOGGLE_OPTIONS):
        y = ROW_START_Y + i * ROW_STEP
        label_surf = item_font.render(label, True, TITLE_COLOR)
        screen.blit(label_surf, (ROW_X_LABEL, y + (BTN_H - label_surf.get_height()) // 2))

        rect = _option_rect(i)
        hovered = rect.collidepoint(mouse_pos)
        value = settings[key]
        text = "Вкл" if value else "Выкл"

        if value:
            bg = ACTIVE_BG_HOVER if hovered else ACTIVE_BG
            border = ACTIVE_BORDER_HOVER if hovered else ACTIVE_BORDER_HOVER
            text_color = ACTIVE_TEXT
        else:
            bg = (225, 222, 215)
            border = (195, 190, 182)
            text_color = (120, 115, 110)

        pygame.draw.rect(screen, bg, rect, border_radius=10)
        pygame.draw.rect(screen, border, rect, 2, border_radius=10)
        val_surf = btn_font.render(text, True, text_color)
        val_rect = val_surf.get_rect(center=rect.center)
        screen.blit(val_surf, val_rect)

    theme_index = len(TOGGLE_OPTIONS)
    y = ROW_START_Y + theme_index * ROW_STEP
    label_surf = item_font.render("Тема доски", True, TITLE_COLOR)
    screen.blit(label_surf, (ROW_X_LABEL, y + (BTN_H - label_surf.get_height()) // 2))

    theme_rect = _option_rect(theme_index)
    theme_hovered = theme_rect.collidepoint(mouse_pos)
    theme_name = BOARD_THEMES[settings["board_theme"]]["name"]

    bg = ACTIVE_BG_HOVER if theme_hovered else ACTIVE_BG
    border = ACTIVE_BORDER_HOVER if theme_hovered else ACTIVE_BG
    pygame.draw.rect(screen, bg, theme_rect, border_radius=10)
    pygame.draw.rect(screen, border, theme_rect, 2, border_radius=10)
    theme_surf = btn_font.render(theme_name, True, ACTIVE_TEXT)
    theme_text_rect = theme_surf.get_rect(center=theme_rect.center)
    screen.blit(theme_surf, theme_text_rect)

    back_hovered = BACK_RECT.collidepoint(mouse_pos)
    back_bg = ACTIVE_BG_HOVER if back_hovered else ACTIVE_BG
    back_border = ACTIVE_BORDER if back_hovered else ACTIVE_BORDER
    pygame.draw.rect(screen, back_bg, BACK_RECT, border_radius=10)
    pygame.draw.rect(screen, back_border, BACK_RECT, 2, border_radius=10)
    back_surf = item_font.render("Назад", True, ACTIVE_TEXT)
    back_text_rect = back_surf.get_rect(center=BACK_RECT.center)
    screen.blit(back_surf, back_text_rect)

def handle_settings_click(mouse_pos, settings):
    for i, (key, _) in enumerate(TOGGLE_OPTIONS):
        if _option_rect(i).collidepoint(mouse_pos):
            settings[key] = not settings[key]
            return None

    theme_index = len(TOGGLE_OPTIONS)
    if _option_rect(theme_index).collidepoint(mouse_pos):
        keys = list(BOARD_THEMES.keys())
        idx = keys.index(settings["board_theme"])
        settings["board_theme"] = keys[(idx + 1) % len(keys)]
        return None

    if BACK_RECT.collidepoint(mouse_pos):
        return "back"

    return None