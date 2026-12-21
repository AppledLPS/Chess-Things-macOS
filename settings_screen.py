import pygame

from settings import WINDOW_WIDTH, WINDOW_HEIGHT
from menu import (
    MENU_BG, TITLE_COLOR,
    ACTIVE_BG, ACTIVE_BG_HOVER, ACTIVE_BORDER, ACTIVE_BORDER_HOVER, ACTIVE_TEXT,
    update_particles, draw_particles,
)
from fonts import heavy, semibold
from locales import t

DEFAULT_SETTINGS = {
    "show_coords": True,
    "show_hints": True,
    "show_last_move": True,
    "show_check_lines": True,
    "board_theme": "classic",
    "ui_language": "en",
    "piece_style": "latin",
}

BOARD_THEMES = {
    "classic": {"name": "Классика", "light": (240, 217, 181), "dark": (181, 136, 99)},
    "green": {"name": "Зеленая", "light": (238, 238, 210), "dark": (118, 150, 86)},
    "blue": {"name": "Синяя", "light": (222, 227, 230), "dark": (140, 162, 173)},
    "wood": {"name": "Дерево", "light": (222, 184, 135), "dark": (139, 90, 43)},
    "gray": {"name": "Серая", "light": (220, 220, 220), "dark": (110, 110, 110)},
    "night": {"name": "Ночь", "light": (120, 130, 160), "dark": (50, 60, 90)},
}

TOGGLE_OPTIONS = [
    ("show_coords", "settings_coords"),
    ("show_hints", "settings_hints"),
    ("show_last_move", "settings_last_move"),
    ("show_check_lines", "settings_check_lines")
]

THEME_THUMB_SIZE = 75
THEME_THUMB_GAP = 12
THEME_THUMB_Y = 545
THEMES_TITLE_Y = 520

def _theme_thumb_rects():
    keys = list(BOARD_THEMES.keys())
    total = len(keys) * THEME_THUMB_SIZE + (len(keys) - 1) * THEME_THUMB_GAP
    start_x = (WINDOW_WIDTH - total) // 2
    rects = {}
    for i, key in enumerate(keys):
        rects[key] = pygame.Rect(
            start_x + i * (THEME_THUMB_SIZE + THEME_THUMB_GAP),
            THEME_THUMB_Y,
            THEME_THUMB_SIZE,
            THEME_THUMB_SIZE
        )
    return rects

def _draw_theme_thumb(screen, rect, theme, selected, hovered):
    half = rect.width // 2
    pygame.draw.rect(screen, theme["light"], (rect.x, rect.y, half, half))
    pygame.draw.rect(screen, theme["dark"], (rect.x + half, rect.y, half, half))
    pygame.draw.rect(screen, theme["dark"], (rect.x, rect.y + half, half, half))
    pygame.draw.rect(screen, theme["light"], (rect.x + half, rect.y + half, half, half))

    if selected:
        pygame.draw.rect(screen, TITLE_COLOR, rect, 4)
    elif hovered:
        pygame.draw.rect(screen, TITLE_COLOR, rect, 2)
    else:
        pygame.draw.rect(screen, (180, 175, 168), rect, 1)

_fonts = None

def _get_fonts():
    global _fonts
    if _fonts is None:
        title_font = heavy(64)
        item_font = semibold(28)
        btn_font = semibold(24)
        theme_label_font = semibold(16)
        _fonts = (title_font, item_font, btn_font, theme_label_font)
    return _fonts

ROW_START_Y = 140
ROW_STEP = 55
ROW_X_LABEL = 280
ROW_X_BTN = 760
BTN_W = 200
BTN_H = 45

CYCLER_START_Y = 390
CYCLER_STEP = 60
CYCLET_BTN_H = 45

CYCLER_OPTIONS = [
    ("ui_language", "settings_ui_language", ["ru", "en"]),
    ("piece_style", "settings_piece_style", ["latin", "cyrillic"])
]

def _value_label(key, value, lang):
    if key == "ui_language":
        return t(f"lang_{value}", lang)
    if key == "piece_style":
        return t(f"style_{value}", lang)
    return value

def _cycler_btn_rect(index):
    return pygame.Rect(ROW_X_BTN, CYCLER_START_Y + index * CYCLER_STEP, BTN_W, CYCLET_BTN_H)

BACK_RECT = pygame.Rect(450, 700, 300, 55)

def _option_rect(index):
    return pygame.Rect(ROW_X_BTN, ROW_START_Y + index * ROW_STEP, BTN_W, BTN_H)

def draw_setting(screen, settings):
    lang = settings["ui_language"]
    screen.fill(MENU_BG)
    update_particles()
    draw_particles(screen)

    title_font, item_font, btn_font, theme_label_font = _get_fonts()
    title = title_font.render(t("settings_title", lang), True, TITLE_COLOR)
    title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, 100))
    screen.blit(title, title_rect)

    mouse_pos = pygame.mouse.get_pos()

    for i, (key, label) in enumerate(TOGGLE_OPTIONS):
        y = ROW_START_Y + i * ROW_STEP
        label_surf = item_font.render(t(label, lang), True, TITLE_COLOR)
        screen.blit(label_surf, (ROW_X_LABEL, y + (BTN_H - label_surf.get_height()) // 2))

        rect = _option_rect(i)
        hovered = rect.collidepoint(mouse_pos)
        value = settings[key]
        text = t("settings_on", lang) if value else t("settings_off", lang)

        if value:
            bg = ACTIVE_BG_HOVER if hovered else ACTIVE_BG
            border = ACTIVE_BORDER_HOVER if hovered else ACTIVE_BORDER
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

    themes_title = item_font.render(t("settings_board_theme", lang), True, TITLE_COLOR)
    themes_title_rect = themes_title.get_rect(center=(WINDOW_WIDTH // 2, THEMES_TITLE_Y))
    screen.blit(themes_title, themes_title_rect)

    thumb_rects = _theme_thumb_rects()
    for key, rect in thumb_rects.items():
        theme = BOARD_THEMES[key]
        selected = settings["board_theme"] == key
        hovered = rect.collidepoint(mouse_pos)

        _draw_theme_thumb(screen, rect, theme, selected, hovered)

        label_surf = theme_label_font.render(t(f"theme_{key}", lang), True, TITLE_COLOR)
        label_rect = label_surf.get_rect(center=(rect.centerx, rect.bottom + 14))
        screen.blit(label_surf, label_rect)

    for i, (key, label_key, options) in enumerate(CYCLER_OPTIONS):
        y = CYCLER_START_Y + i * CYCLER_STEP

        label_surf = item_font.render(t(label_key, lang), True, TITLE_COLOR)
        screen.blit(label_surf, (ROW_X_LABEL, y + (CYCLET_BTN_H - label_surf.get_height()) // 2))

        rect = _cycler_btn_rect(i)
        value = settings[key]
        hovered = rect.collidepoint(mouse_pos)

        bg = ACTIVE_BG_HOVER if hovered else ACTIVE_BG
        border = ACTIVE_BORDER_HOVER if hovered else ACTIVE_BORDER
        pygame.draw.rect(screen, bg, rect, border_radius=10)
        pygame.draw.rect(screen, border, rect, 2, border_radius=10)

        val_surf = btn_font.render(_value_label(key, value, lang), True, ACTIVE_TEXT)
        val_rect = val_surf.get_rect(center=rect.center)
        screen.blit(val_surf, val_rect)

    back_hovered = BACK_RECT.collidepoint(mouse_pos)
    back_bg = ACTIVE_BG_HOVER if back_hovered else ACTIVE_BG
    back_border = ACTIVE_BORDER_HOVER if back_hovered else ACTIVE_BORDER
    pygame.draw.rect(screen, back_bg, BACK_RECT, border_radius=10)
    pygame.draw.rect(screen, back_border, BACK_RECT, 2, border_radius=10)
    back_surf = item_font.render(t("settings_back", lang), True, ACTIVE_TEXT)
    back_text_rect = back_surf.get_rect(center=BACK_RECT.center)
    screen.blit(back_surf, back_text_rect)

def handle_settings_click(mouse_pos, settings):
    for i, (key, _) in enumerate(TOGGLE_OPTIONS):
        if _option_rect(i).collidepoint(mouse_pos):
            settings[key] = not settings[key]
            return None

    for key, rect in _theme_thumb_rects().items():
        if rect.collidepoint(mouse_pos):
            settings["board_theme"] = key
            return None

    for i, (key, _, options) in enumerate(CYCLER_OPTIONS):
        if _cycler_btn_rect(i).collidepoint(mouse_pos):
            idx = options.index(settings[key])
            settings[key] = options[(idx + 1) % len(options)]
            return None


    if BACK_RECT.collidepoint(mouse_pos):
        return "back"

    return None