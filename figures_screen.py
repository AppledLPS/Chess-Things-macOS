import pygame

from settings import WINDOW_WIDTH
from menu import (
    MENU_BG, TITLE_COLOR,
    ACTIVE_BG, ACTIVE_BG_HOVER, ACTIVE_BORDER, ACTIVE_BORDER_HOVER,
    DISABLED_BG, DISABLED_BORDER,
    update_particles, draw_particles, ACTIVE_TEXT,
)
from pieces_data import PIECES
from fonts import heavy, semibold
from locales import t, piece_letter
from settings_screen import BOARD_THEMES


CARD_SIZE = 130
CARD_GAP = 20
CARD_START_Y = 220
CARD_RADIUS = 48
BADGE_FONT_SIZE_LATIN = 44
BADGE_FONT_SIZE_CYRILLIC = 28

DETAILS_NAME_Y = 430
DETAILS_VALUE_Y = 490
DETAILS_TEXT_START_Y = 530
DETAILS_LINE_STEP = 40

BACK_RECT = pygame.Rect(450, 730, 300, 55)

SCHEME_CELL = 42
SCHEME_SIZE = SCHEME_CELL * 5
SCHEME_X = 850
SCHEME_Y = 480

_fonts = None
_badge_cache = {}

def _get_fonts():
    global _fonts
    if _fonts is None:
        title_font = heavy(56)
        name_font = heavy(40)
        body_font = semibold(22)
        label_font = semibold(20)
        card_label_font = semibold(16)
        _fonts = (title_font, name_font, body_font, label_font, card_label_font)
    return _fonts

def _card_rects():
    n = len(PIECES)
    total = n * CARD_SIZE + (n - 1) * CARD_GAP
    start_x = (WINDOW_WIDTH - total) // 2
    rects = []
    for i in range(n):
        x = start_x + i * (CARD_SIZE + CARD_GAP)
        rects.append(pygame.Rect(x, CARD_START_Y, CARD_SIZE, CARD_SIZE))
    return rects

def _get_badge(radius, fill_color, outline_color, outline_width, letter_text, text_color, font_size):
    key = (radius, fill_color, outline_color, outline_width, letter_text, text_color, font_size)
    if key in _badge_cache:
        return _badge_cache[key]

    scale = 4
    size = radius * 2 + 4
    big_size = size * scale
    big_surf = pygame.Surface((big_size, big_size), pygame.SRCALPHA)
    big_surf.fill((outline_color[0], outline_color[1], outline_color[2], 0))
    big_center = big_size // 2
    pygame.draw.circle(big_surf, fill_color, (big_center, big_center), radius * scale)
    pygame.draw.circle(big_surf, outline_color, (big_center, big_center), radius * scale, outline_width * scale)
    surf = pygame.transform.smoothscale(big_surf, (size, size))

    font = heavy(font_size)
    text_surf = font.render(letter_text, True, text_color)
    text_rect = text_surf.get_rect(center=(size // 2, size // 2))
    surf.blit(text_surf, text_rect)

    _badge_cache[key] = surf
    return surf

def _draw_move_pattern(screen, piece, settings, x, y):
    theme = BOARD_THEMES[settings["board_theme"]]

    for r in range(5):
        for c in range(5):
            color = theme["light"] if (r + c) % 2 == 0 else theme["dark"]
            rect = pygame.Rect(x + c * SCHEME_CELL, y + r * SCHEME_CELL, SCHEME_CELL, SCHEME_CELL)
            pygame.draw.rect(screen, color, rect)

    pattern = piece["pattern"]

    for dr, dc in pattern["moves"]:
        r, c = 2 + dr, 2 + dc
        if 0 <= r < 5 and 0 <= c < 5:
            cx = x + c * SCHEME_CELL + SCHEME_CELL // 2
            cy = y + r * SCHEME_CELL + SCHEME_CELL // 2
            pygame.draw.circle(screen, (100, 255, 100), (cx, cy), 9)

    for dr, dc in pattern.get("captures_only", []):
        r, c = 2 + dr, 2 + dc
        if 0 <= r < 5 and 0 <= c < 5:
            cx = x + c * SCHEME_CELL + SCHEME_CELL // 2
            cy = y + r * SCHEME_CELL + SCHEME_CELL // 2
            pygame.draw.circle(screen, (255, 160, 60), (cx, cy), 9)
            pygame.draw.circle(screen, (255, 255, 255), (cx, cy), 9, 2)

    center_x = x + 2 * SCHEME_CELL + SCHEME_CELL // 2
    center_y = y + 2 * SCHEME_CELL + SCHEME_CELL // 2
    radius = SCHEME_CELL // 2 - 4

    letter = piece_letter(piece["letter"], settings["piece_style"])
    pygame.draw.circle(screen, (255, 255, 255), (center_x, center_y), radius)
    pygame.draw.circle(screen, (0, 0, 0), (center_x, center_y), radius, 3)

    font = heavy(28 if len(letter) == 1 else 18)
    text_surf = font.render(letter, True, (0, 0, 0))
    text_rect = text_surf.get_rect(center=(center_x, center_y))
    screen.blit(text_surf, text_rect)

    pygame.draw.rect(screen, TITLE_COLOR, (x - 2, y - 2, SCHEME_SIZE + 4, SCHEME_SIZE + 4), 2)

def draw_figures(screen, settings, selected_index):
    lang = settings["ui_language"]
    style = settings["piece_style"]

    screen.fill(MENU_BG)
    update_particles()
    draw_particles(screen)

    title_font, name_font, body_font, label_font, card_label_font = _get_fonts()

    title = title_font.render(t("menu_figures", lang), True, TITLE_COLOR)
    title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, 120))
    screen.blit(title, title_rect)

    mouse_pos = pygame.mouse.get_pos()
    rects = _card_rects()

    for i, (piece, rect) in enumerate(zip(PIECES, rects)):
        selected = (i == selected_index)
        hovered = rect.collidepoint(mouse_pos)

        if selected:
            fill = ACTIVE_BG
            outline = ACTIVE_BORDER
            outline_width = 4
            text_color = ACTIVE_TEXT
        elif hovered:
            fill = DISABLED_BG
            outline = ACTIVE_BORDER_HOVER
            outline_width = 3
            text_color = TITLE_COLOR
        else:
            fill = DISABLED_BG
            outline = DISABLED_BORDER
            outline_width = 2
            text_color = TITLE_COLOR

        letter = piece_letter(piece["letter"], style)
        font_size = BADGE_FONT_SIZE_LATIN if len(letter) == 1 else BADGE_FONT_SIZE_CYRILLIC
        badge = _get_badge(CARD_RADIUS, fill, outline, outline_width, letter, text_color, font_size)
        badge_rect = badge.get_rect(center=rect.center)
        screen.blit(badge, badge_rect)

    if 0 <= selected_index < len(PIECES):
        piece = PIECES[selected_index]

        name_surf = name_font.render(piece["name"][lang], True, TITLE_COLOR)
        name_rect = name_surf.get_rect(center=(WINDOW_WIDTH // 2, DETAILS_NAME_Y))
        screen.blit(name_surf, name_rect)

        value_text = "-" if piece["value"] is None else str(piece["value"])
        value_line = f"{t("figures_value", lang)}: {value_text}"
        value_surf = body_font.render(value_line, True, TITLE_COLOR)
        value_rect = value_surf.get_rect(center=(WINDOW_WIDTH // 2, DETAILS_VALUE_Y))
        screen.blit(value_surf, value_rect)

        text_x = 120
        y = DETAILS_TEXT_START_Y

        moves_line = f"{t("figures_moves", lang)}: {piece["moves"][lang]}"
        moves_surf = body_font.render(moves_line, True, TITLE_COLOR)
        screen.blit(moves_surf, (text_x, y))
        y += DETAILS_LINE_STEP

        if piece.get("notes"):
            notes_line = f"{t("figures_notes", lang)}: {piece["notes"][lang]}"
            notes_surf = body_font.render(notes_line, True, TITLE_COLOR)
            screen.blit(notes_surf, (text_x, y))

        _draw_move_pattern(screen, piece, settings, SCHEME_X, SCHEME_Y)

    back_hovered = BACK_RECT.collidepoint(mouse_pos)
    back_bg = ACTIVE_BG_HOVER if back_hovered else ACTIVE_BG
    back_border = ACTIVE_BORDER_HOVER if back_hovered else ACTIVE_BORDER
    pygame.draw.rect(screen, back_bg, BACK_RECT, border_radius=10)
    pygame.draw.rect(screen, back_border, BACK_RECT, 2, border_radius=10)
    back_surf = body_font.render(t("figures_back", lang), True, ACTIVE_TEXT)
    back_text_rect = back_surf.get_rect(center=BACK_RECT.center)
    screen.blit(back_surf, back_text_rect)

def handle_figures_click(mouse_pos, selected_index):
    rects = _card_rects()
    for i, rect in enumerate(rects):
        if rect.collidepoint(mouse_pos):
            return None, i
    if BACK_RECT.collidepoint(mouse_pos):
        return "back", selected_index
    return None, selected_index