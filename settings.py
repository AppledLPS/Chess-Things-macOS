WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 800
BOARD_SIZE = 8
SQUARE_SIZE = WINDOW_HEIGHT // BOARD_SIZE
BOARD_OFFSET_X = 200

LIGHT_COLOR = (240, 217, 181)
DARK_COLOR = (181, 136, 99)

PANEL_COLOR = (40, 40, 40)
UI_TEXT_COLOR = (255, 255, 255)

def lerp(a, b, t):
    return a + (b - a) * t

def lerp_color(c1, c2, t):
    return (
        int(c1[0] + (c2[0] - c1[0]) * t),
        int(c1[1] + (c2[1] - c1[1]) * t),
        int(c1[2] + (c2[2] - c1[2]) * t),
    )

PIECE_VALUES = {
    "P": 1,
    "N": 3,
    "B": 3,
    "R": 5,
    "Q": 9,
    "K": 0,
}