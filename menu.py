import pygame

from settings import WINDOW_WIDTH, WINDOW_HEIGHT

MENU_BUTTONS = {
    "play": pygame.Rect(350, 320, 500, 60),
    "bot": pygame.Rect(350, 400, 500, 60),
    "figures": pygame.Rect(350, 480, 500, 60),
    "settings": pygame.Rect(350, 560, 500, 60),
    "quit": pygame.Rect(350, 640, 500, 60)
}

ACTIVE_BUTTONS = ("play", "quit")

LABELS = {
    "play": "Игра на одном компьютере",
    "bot": "Игра с ботом",
    "figures": "Библиотека фигур",
    "settings": "Настройки",
    "quit": "Выход"
}

MENU_BG = (20, 20, 20)
TITLE_COLOR = (255, 255, 255)

ACTIVE_BG = (60, 60, 60)
ACTIVE_BG_HOVER = (40, 40, 40)
ACTIVE_BORDER = (200, 200, 200)
ACTIVE_BORDER_HOVER = (255, 255, 255)
ACTIVE_TEXT = (255, 255, 255)

DISABLED_BG = (35, 35, 35)
DISABLED_BORDER = (80, 80, 80)
DISABLED_TEXT = (120, 120, 120)

_fonts = None

def _get_fonts():
    global _fonts
    if _fonts is None:
        title_font = pygame.font.SysFont("SF-Pro-Rounded-Heavy", 80)
        menu_font = pygame.font.SysFont("SF-Pro-Rounded-SemiBold", 28)
        menu_hover_font = pygame.font.SysFont("SF-Pro-Rounded-SemiBold", 29)
        _fonts = (title_font, menu_font, menu_hover_font)
    return _fonts

def draw_menu(screen):
    screen.fill(MENU_BG)
    title_font, menu_font, menu_hover_font = _get_fonts()

    title_surf = title_font.render("Chess Things", True, TITLE_COLOR)
    title_rect = title_surf.get_rect(center=(WINDOW_WIDTH // 2, 180))
    screen.blit(title_surf, title_rect)

    mouse_pos = pygame.mouse.get_pos()

    for key, rect in MENU_BUTTONS.items():
        is_active = key in ACTIVE_BUTTONS
        is_hovered = is_active and rect.collidepoint(mouse_pos)

        if is_active:
            if is_hovered:
                color = ACTIVE_BG_HOVER
                border = ACTIVE_BORDER_HOVER
            else:
                color = ACTIVE_BG
                border = ACTIVE_BORDER
            text_color = ACTIVE_TEXT
        else:
            color = DISABLED_BG
            border = DISABLED_BORDER
            text_color = DISABLED_TEXT

        draw_rect = rect.inflate(6, 6) if is_hovered else rect

        pygame.draw.rect(screen, color, draw_rect, border_radius=10)
        pygame.draw.rect(screen, border, draw_rect, 2, border_radius=10)

        font_to_use = menu_hover_font if is_hovered else menu_font
        surf = font_to_use.render(LABELS[key], True, text_color)
        trect = surf.get_rect(center=rect.center)
        screen.blit(surf, trect)