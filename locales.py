TRANSLATIONS = {
    "ru": {
        "menu_play": "Игра на одном компьютере",
        "menu_bot": "Игра с ботом",
        "menu_figures": "Библиотека фигур",
        "menu_settings": "Настройки",
        "menu_quit": "Выход",

        "settings_title": "Настройки",
        "settings_coords": "Координаты доски",
        "settings_hints": "Подсказки ходов",
        "settings_last_move": "Подсветка последнего хода",
        "settings_check_lines": "Линии шаха",
        "settings_on": "Вкл",
        "settings_off": "Выкл",
        "settings_board_theme": "Тема доски",
        "settings_ui_language": "Язык интерфейса",
        "settings_piece_style": "Буквы на фигурах",
        "settings_back": "Назад",

        "theme_classic": "Классика",
        "theme_green": "Зелёная",
        "theme_blue": "Синяя",
        "theme_wood": "Дерево",
        "theme_gray": "Серая",
        "theme_night": "Ночь",

        "lang_ru": "Русский",
        "lang_en": "Английский",

        "style_latin": "Латиница",
        "style_cyrillic": "Кириллица",

        "figures_value": "Ценность",
        "figures_moves": "Ходит",
        "figures_notes": "Особенности",
        "figures_back": "Назад",

        "game_turn_white": "Ход: Белые",
        "game_turn_black": "Ход: Черные",
        "game_history": "История:",
        "game_score_equal": "Перевес: 0 ",
        "game_score_white": "Белые +{n}",
        "game_score_black": "Черные +{n}",
        "game_menu_btn": "В меню",
        "game_new_game_btn": "Новая игра",
        "game_promotion_title": "Выбор фигуры:",
        "game_promo_Q": "Ферзь",
        "game_promo_R": "Ладья",
        "game_promo_B": "Слон",
        "game_promo_N": "Конь",
        "game_check": "Шах!",
        "game_mate": "МАТ!",
        "game_stalemate": "ПАТ!",
        "game_win_white": "Победа: Белые",
        "game_win_black": "Победа: Черные",
        "game_draw": "Ничья",
    },
    "en": {
        "menu_play": "Play on one computer",
        "menu_bot": "Play vs bot",
        "menu_figures": "Piece library",
        "menu_settings": "Settings",
        "menu_quit": "Quit",

        "settings_title": "Settings",
        "settings_coords": "Board coordinates",
        "settings_hints": "Move hints",
        "settings_last_move": "Last move highlight",
        "settings_check_lines": "Check lines",
        "settings_on": "On",
        "settings_off": "Off",
        "settings_board_theme": "Board theme",
        "settings_ui_language": "Interface language",
        "settings_piece_style": "Piece letters",
        "settings_back": "Back",

        "theme_classic": "Classic",
        "theme_green": "Green",
        "theme_blue": "Blue",
        "theme_wood": "Wood",
        "theme_gray": "Gray",
        "theme_night": "Night",

        "lang_ru": "Russian",
        "lang_en": "English",

        "style_latin": "Latin",
        "style_cyrillic": "Cyrillic",

        "figures_value": "Value",
        "figures_moves": "Moves",
        "figures_notes": "Notes",
        "figures_back": "Back",

        "game_turn_white": "Turn: White",
        "game_turn_black": "Turn: Black",
        "game_history": "History:",
        "game_score_equal": "Advantage: 0",
        "game_score_white": "White +{n}",
        "game_score_black": "Black +{n}",
        "game_menu_btn": "Menu",
        "game_new_game_btn": "New game",
        "game_promotion_title": "Choose piece:",
        "game_promo_Q": "Queen",
        "game_promo_R": "Rook",
        "game_promo_B": "Bishop",
        "game_promo_N": "Knight",
        "game_check": "Check!",
        "game_mate": "MATE!",
        "game_stalemate": "STALEMATE!",
        "game_win_white": "Winner: White",
        "game_win_black": "Winner: Black",
        "game_draw": "Draw",
    },
}

def t(key, lang="ru"):
    return TRANSLATIONS.get(lang, TRANSLATIONS["ru"]).get(key, key)

PIECE_LETTERS = {
    "latin": {
        "K": "K", "Q": "Q", "R": "R", "B": "B", "N": "N", "P": "P",
    },
    "cyrillic": {
        "K": "Кр", "Q": "Ф", "R": "Л", "B": "С", "N": "К", "P": "П",
    }
}

def piece_letter(piece, style="latin"):
    if piece is None:
        return ""
    base = piece.upper()
    return PIECE_LETTERS.get(style, PIECE_LETTERS["latin"]).get(base, base)