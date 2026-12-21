import pygame
import math

from fonts import heavy, semibold
from settings import *
from rules import *
from board import get_initial_board
from menu import MENU_BUTTONS, draw_menu, MENU_BG, update_particles, draw_particles, TITLE_COLOR, set_particle_palette
from settings_screen import DEFAULT_SETTINGS, BOARD_THEMES, draw_setting, handle_settings_click
from figures_screen import draw_figures, handle_figures_click
from locales import piece_letter, t
from storage import load_settings, save_settings

pygame.init()

screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Chess Things")

board = get_initial_board()

figure_fonts = [heavy(60 + i) for i in range(5)]
figure_fonts_short = [heavy(44 + i) for i in range(5)]
ui_font = semibold(30)
ui_font_hover = semibold(31)
small_ui_font = semibold(20)
coord_font = semibold(14)

def get_square_name(row, col):
    file_letter = chr(97 + col)
    rank_number = str(8 - row)
    return f"{file_letter}{rank_number}"

def get_disambiguation(board, start_row, start_col, end_row, end_col, piece, moved_pieces, en_passant_target):
    if piece.upper() in ("P", "K"):
        return ""

    same_pieces = []
    for r in range(8):
        for c in range(8):
            if r == start_row and c == start_col:
                continue
            if board[r][c] == piece:
                if is_move_legal(board, r, c, end_row, end_col, piece, moved_pieces, en_passant_target):
                    same_pieces.append((r, c))

    if not same_pieces:
        return ""

    same_col = any(c == start_col for r, c in same_pieces)
    same_row = any(r == start_row for r, c in same_pieces)

    if not same_col:
        return chr(97 + start_col)
    elif not same_row:
        return str(8 - start_row)
    else:
        return f"{chr(97 + start_col)}{8 - start_row}"

def draw_game(
        screen, board, selected_square, current_turn, moved_pieces, en_passant_target, last_move,
        settings
):
    theme = BOARD_THEMES[settings["board_theme"]]
    light_color = theme["light"]
    dark_color = theme['dark']

    in_check = is_in_check(board, current_turn)
    king_pos = find_king(board, current_turn)

    attackers = []
    if in_check and king_pos is not None:
        enemy_color = "b" if current_turn == "w" else "w"
        king_row, king_col = king_pos
        attackers = get_attackers(board, king_row, king_col, enemy_color)

    capture_targets = []

    mouse_pos = pygame.mouse.get_pos()
    hovered_cell = None
    if BOARD_OFFSET_X <= mouse_pos[0] < BOARD_OFFSET_X + BOARD_SIZE * SQUARE_SIZE and 0 <= mouse_pos[1] < BOARD_SIZE * SQUARE_SIZE:
        hovered_cell = (mouse_pos[1] // SQUARE_SIZE, (mouse_pos[0] - BOARD_OFFSET_X) // SQUARE_SIZE)

    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            if (row + col) % 2 == 0:
                color = light_color
            else:
                color = dark_color

            x = col * SQUARE_SIZE + BOARD_OFFSET_X
            y = row * SQUARE_SIZE

            pygame.draw.rect(screen, color, (x, y, SQUARE_SIZE, SQUARE_SIZE))

            if selected_square is not None and settings["show_hints"]:
                start_row, start_col = selected_square
                selected_piece = board[start_row][start_col]

                is_valid_move = is_move_legal(board, start_row, start_col, row, col, selected_piece, moved_pieces,
                                              en_passant_target)

                if is_valid_move:
                    if board[row][col] is None:
                        dot_rect = green_dot_surface.get_rect(center=(x + SQUARE_SIZE // 2, y + SQUARE_SIZE // 2))
                        screen.blit(green_dot_surface, dot_rect)
                    else:
                        capture_targets.append((row, col))

            if last_move is not None and settings["show_last_move"]:
                lr1, lc1, lr2, lc2 = last_move
                if (row, col) == (lr1, lc1) or (row, col) == (lr2, lc2):
                    highlight = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
                    highlight.fill((255, 255, 100, 80))
                    screen.blit(highlight, (x, y))

    if in_check and king_pos is not None and settings["show_check_lines"]:
        king_row, king_col = king_pos
        cache_key = (king_pos, tuple(sorted(attackers)))

        if cache_key not in attack_line_cache:
            scale = 2
            board_pixels = BOARD_SIZE * SQUARE_SIZE
            big_surf = pygame.Surface((board_pixels * scale, board_pixels * scale), pygame.SRCALPHA)

            big_surf.fill((255, 150, 150, 0))

            king_cx_big = (king_col * SQUARE_SIZE + SQUARE_SIZE // 2) * scale
            king_cy_big = (king_row * SQUARE_SIZE + SQUARE_SIZE // 2) * scale

            for atk_row, atk_col in attackers:
                atk_cx_big = (atk_col * SQUARE_SIZE + SQUARE_SIZE // 2) * scale
                atk_cy_big = (atk_row * SQUARE_SIZE + SQUARE_SIZE // 2) * scale

                distance = math.hypot(king_cx_big - atk_cx_big, king_cy_big - atk_cy_big)
                steps = int(distance)
                if steps == 0:
                    continue

                for i in range(steps):
                    t = i / steps
                    x1 = atk_cx_big + (king_cx_big - atk_cx_big) * t
                    y1 = atk_cy_big + (king_cy_big - atk_cy_big) * t
                    x2 = atk_cx_big + (king_cx_big - atk_cx_big) * (t + 1 / steps)
                    y2 = atk_cy_big + (king_cy_big - atk_cy_big) * (t + 1 / steps)

                    r = 255
                    g = int(150 - 150 * t)
                    b = int(150 - 150 * t)
                    pygame.draw.line(big_surf, (r, g, b), (x1, y1), (x2, y2), 5 * scale)

            attack_line_cache[cache_key] = pygame.transform.smoothscale(big_surf, (board_pixels, board_pixels))

        screen.blit(attack_line_cache[cache_key], (BOARD_OFFSET_X, 0))

    seen_figure_keys = set()
    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            piece = board[row][col]
            x = col * SQUARE_SIZE + BOARD_OFFSET_X
            y = row * SQUARE_SIZE
            if piece is not None:
                seen_figure_keys.add((row, col))
                center_x = x + SQUARE_SIZE // 2
                center_y = y + SQUARE_SIZE // 2
                is_hovered = (
                    hovered_cell == (row, col)
                    and selected_square is None
                    and ((current_turn == "w" and piece.isupper()) or (current_turn == "b" and piece.islower()))
                )

                progress = _get_figure_progress((row, col), is_hovered)

                radius = (SQUARE_SIZE // 2) - 5 + int(round(2 * progress))
                pull_x = int((mouse_pos[0] - center_x) / (SQUARE_SIZE / 2) * 3 * progress)
                pull_y = int((mouse_pos[1] - center_y) / (SQUARE_SIZE / 2) * 3 * progress)

                if piece.isupper():
                    fill_color = (255, 255, 255)
                    outline_color = (0, 0, 0)
                    text_color = (0, 0, 0)
                else:
                    fill_color = (0, 0, 0)
                    outline_color = (255, 255, 255)
                    text_color = (255, 255, 255)

                outline_width = 9

                if (row, col) in attackers:
                    outline_color = (255, 150, 150)
                    outline_width = 12

                if (row, col) in capture_targets:
                    outline_color = (255, 215, 0)
                    outline_width = 12

                if in_check and king_pos == (row, col):
                    outline_color = (255, 0, 0)
                    outline_width = 12

                if selected_square == (row, col):
                    outline_color = (100, 255, 100)
                    outline_width = 12

                cache_key = (fill_color, outline_color, outline_width, radius)
                if cache_key not in circle_cache:
                    scale = 12
                    big_size = SQUARE_SIZE * scale
                    big_surf = pygame.Surface((big_size, big_size), pygame.SRCALPHA)

                    big_surf.fill((outline_color[0], outline_color[1], outline_color[2], 0))

                    big_center = big_size // 2
                    big_radius = radius * scale
                    big_wigth = outline_width * scale

                    pygame.draw.circle(big_surf, fill_color, (big_center, big_center), big_radius)
                    pygame.draw.circle(big_surf, outline_color, (big_center, big_center), big_radius, big_wigth)

                    circle_cache[cache_key] = pygame.transform.smoothscale(big_surf, (SQUARE_SIZE, SQUARE_SIZE))

                screen.blit(circle_cache[cache_key], (x + pull_x, y + pull_y))

                font_idx = int(round(progress * 4))
                piece_text = piece_letter(piece, settings["piece_style"])
                if len(piece_text) > 1:
                    text_font = figure_fonts_short[font_idx]
                else:
                    text_font = figure_fonts[font_idx]
                text_surface = text_font.render(piece_text, True, text_color)
                text_rect = text_surface.get_rect(center=(center_x + pull_x, center_y + pull_y))
                screen.blit(text_surface, text_rect)

            if settings["show_coords"]:
                if (row + col) % 2 == 0:
                    coord_color = dark_color
                else:
                    coord_color = light_color

                if row == 7:
                    file_letter = chr(97 + col)
                    letter_surf = coord_font.render(file_letter, True, coord_color)
                    screen.blit(letter_surf, (x + SQUARE_SIZE - 16, y + SQUARE_SIZE - 18))

                if col == 0:
                    rank_number = str(8 - row)
                    number_surf = coord_font.render(rank_number, True, coord_color)
                    screen.blit(number_surf, (x + 4, y + 2))

    for k in list(figure_hover_progress.keys()):
        if k not in seen_figure_keys:
            del figure_hover_progress[k]

def handle_click(board, row, col, selected_square, current_turn, promotion_pending,
                 moved_pieces, en_passant_target, move_history, captured_pieces, last_move):
    if promotion_pending is not None:
        return selected_square, current_turn, promotion_pending, en_passant_target, last_move

    if row < 0 or row >= BOARD_SIZE or col < 0 or col >= BOARD_SIZE:
        return selected_square, current_turn, promotion_pending, en_passant_target, last_move

    if selected_square is not None:
        start_row, start_col = selected_square
        move_made = False

        if start_row == row and start_col == col:
            selected_square = None
        else:
            piece_to_move = board[start_row][start_col]

            if is_move_legal(board, start_row, start_col, row, col, piece_to_move, moved_pieces, en_passant_target):
                move_made = True

            if move_made:
                disambig = get_disambiguation(
                    board, start_row, start_col, row, col, piece_to_move, moved_pieces, en_passant_target
                )

                is_capture = board[row][col] is not None

                if (piece_to_move == "P" or piece_to_move == "p") and start_col != col and board[row][col] is None:
                    is_capture = True
                    captured_pieces.append(board[start_row][col])
                    board[start_row][col] = None
                elif is_capture:
                    captured_pieces.append(board[row][col])

                board[row][col] = piece_to_move
                board[start_row][start_col] = None
                moved_pieces.add((start_row, start_col))
                last_move = (start_row, start_col, row, col)

                piece_letter = piece_to_move.upper()
                end_name = get_square_name(row, col)

                if piece_letter == "K" and abs(start_col - col) == 2:
                    if col == 6:
                        move_str = "O-O"
                    else:
                        move_str = "O-O-O"
                else:
                    if piece_letter == "P":
                        if is_capture:
                            piece_letter = chr(97 + start_col)
                        else:
                            piece_letter = ""
                    capture_mark = "x" if is_capture else ""
                    move_str = f"{piece_letter}{disambig}{capture_mark}{end_name}"

                enemy_color = "b" if piece_to_move.isupper() else "w"

                new_en_passant = None
                if (piece_to_move == "P" or piece_to_move == "p") and abs(start_row - row) == 2:
                    new_en_passant = ((start_row + row) // 2, col)
                en_passant_target = new_en_passant

                if is_in_check(board, enemy_color):
                    if not has_any_legal_moves(board, enemy_color, moved_pieces, en_passant_target):
                        move_str += "#"
                    else:
                        move_str += "+"

                move_history.append(move_str)

                if (piece_to_move == "K" or piece_to_move == "k") and abs(start_col - col) == 2:
                    if col == 6:
                        board[row][5] = board[row][7]
                        board[row][7] = None
                        moved_pieces.add((row, 7))
                    elif col == 2:
                        board[row][3] = board[row][0]
                        board[row][0] = None
                        moved_pieces.add((row, 0))

                if (piece_to_move == "P" and row == 0) or (piece_to_move == "p" and row == 7):
                    promotion_pending = (row, col)
                else:
                    current_turn = "b" if current_turn == "w" else "w"

            selected_square = None

    else:
        if board[row][col] is not None:
            piece = board[row][col]
            if (current_turn == "w" and piece.isupper()) or (current_turn == "b" and piece.islower()):
                selected_square = (row, col)

    return selected_square, current_turn, promotion_pending, en_passant_target, last_move

def make_green_dot():
    radius = 15
    padding = 4
    size = radius * 2 + padding * 2
    scale = 6
    big_size = size * scale
    big_surf = pygame.Surface((big_size, big_size), pygame.SRCALPHA)
    big_surf.fill((100, 255, 100, 0))
    pygame.draw.circle(big_surf, (100, 255, 100), (big_size // 2, big_size // 2), radius * scale)
    return pygame.transform.smoothscale(big_surf, (size, size))

def _get_progress(key, is_hovered):
    target = 1.0 if is_hovered else 0.0
    cur = game_button_progress.get(key, 0.0)
    cur = lerp(cur, target, 0.3)
    if abs(cur - target) < 0.02:
        cur = target
    game_button_progress[key] = cur
    return cur

def _get_figure_progress(key, is_hovered):
    target = 1.0 if is_hovered else 0.0
    cur = figure_hover_progress.get(key, 0.0)
    cur = lerp(cur, target, 0.3)
    if abs(cur - target) < 0.02:
        cur = target
    figure_hover_progress[key] = cur
    return cur

green_dot_surface = make_green_dot()

running = True
selected_square = None
current_turn = "w"
promotion_pending = None
moved_pieces = set()
en_passant_target = None
move_history = []
captured_pieces = []
last_move = None
has_moves = True
in_check = False
circle_cache = {}
attack_line_cache = {}
last_board_fingerprint = None
game_state = "menu"
clock = pygame.time.Clock()
game_button_progress = {}
figure_hover_progress = {}
settings = load_settings()
figures_selected_index = 0

while running:
    clock.tick(60)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                mouse_x, mouse_y = event.pos

                if game_state == "menu":
                    if MENU_BUTTONS["play"].collidepoint(mouse_x, mouse_y):
                        board = get_initial_board()
                        selected_square = None
                        current_turn = "w"
                        promotion_pending = None
                        moved_pieces.clear()
                        en_passant_target = None
                        move_history.clear()
                        captured_pieces.clear()
                        last_move = None
                        attack_line_cache.clear()
                        game_state = "game"
                        figure_hover_progress.clear()
                        game_button_progress.clear()
                    elif MENU_BUTTONS["quit"].collidepoint(mouse_x, mouse_y):
                        running = False
                    elif MENU_BUTTONS["settings"].collidepoint(mouse_x, mouse_y):
                        game_state = "settings"
                    elif MENU_BUTTONS["figures"].collidepoint(mouse_x, mouse_y):
                        game_state = "figures"
                    continue
                if game_state == "settings":
                    if handle_settings_click(event.pos, settings) == "back":
                        game_state = "menu"
                    save_settings(settings)
                    continue
                if game_state == "figures":
                    action, figures_selected_index = handle_figures_click(event.pos, figures_selected_index)
                    if action == "back":
                        game_state = "menu"
                    continue

                button_rect = pygame.Rect(1020, 700, 160, 50)

                menu_button_rect = pygame.Rect(1020, 640, 160, 50)
                if menu_button_rect.collidepoint(mouse_x, mouse_y):
                    game_state = "menu"
                    continue

                if button_rect.collidepoint(mouse_x, mouse_y):
                    board = get_initial_board()
                    selected_square = None
                    current_turn = "w"
                    promotion_pending = None
                    moved_pieces.clear()
                    en_passant_target = None
                    move_history.clear()
                    captured_pieces.clear()
                    last_move = None
                    attack_line_cache.clear()
                    figure_hover_progress.clear()

                elif promotion_pending is not None:
                    promo_rects = {
                        "Q": pygame.Rect(1020, 200, 160, 50),
                        "R": pygame.Rect(1020, 270, 160, 50),
                        "B": pygame.Rect(1020, 340, 160, 50),
                        "N": pygame.Rect(1020, 410, 160, 50)
                    }

                    promo_row, promo_col = promotion_pending

                    for piece_type, rect in promo_rects.items():
                        if rect.collidepoint(mouse_x, mouse_y):
                            if current_turn == "w":
                                board[promo_row][promo_col] = piece_type
                            else:
                                board[promo_row][promo_col] = piece_type.lower()

                            move_history[-1] = move_history[-1] + f"={piece_type}"

                            promotion_pending = None
                            current_turn = "b" if current_turn == "w" else "w"
                            break
                elif BOARD_OFFSET_X <= mouse_x < BOARD_OFFSET_X + 800 and has_moves:
                    col = (mouse_x - BOARD_OFFSET_X) // SQUARE_SIZE
                    row = mouse_y // SQUARE_SIZE
                    selected_square, current_turn, promotion_pending, en_passant_target, last_move = handle_click(
                        board, row, col, selected_square, current_turn, promotion_pending, moved_pieces,
                        en_passant_target, move_history, captured_pieces, last_move
                    )

    theme = BOARD_THEMES[settings["board_theme"]]
    set_particle_palette(theme["light"], theme["dark"])

    if game_state == "menu":
        draw_menu(screen, settings)
        pygame.display.flip()
        continue

    if game_state == "settings":
        draw_setting(screen, settings)
        pygame.display.flip()
        continue

    if game_state == "figures":
        draw_figures(screen, settings, figures_selected_index)
        pygame.display.flip()
        continue

    screen.fill(MENU_BG)

    update_particles()
    draw_particles(screen)

    draw_game(screen, board, selected_square, current_turn, moved_pieces, en_passant_target, last_move, settings)

    lang = settings["ui_language"]
    if current_turn == "w":
        turn_text = t("game_turn_white", lang)
        turn_color = (45, 42, 38)
    else:
        turn_text = t("game_turn_black", lang)
        turn_color = (130, 125, 120)

    text_surface = ui_font.render(turn_text, True, turn_color)
    screen.blit(text_surface, (1020, 50))

    if in_check and has_moves:
        check_surface = ui_font.render(t("game_check", lang), True, (200, 30, 30))
        screen.blit(check_surface, (1020, 100))

    current_fingerprint = tuple(tuple(row) for row in board)
    if current_fingerprint != last_board_fingerprint:
        has_moves = has_any_legal_moves(board, current_turn, moved_pieces, en_passant_target)
        in_check = is_in_check(board, current_turn)
        last_board_fingerprint = current_fingerprint

    mouse_pos = pygame.mouse.get_pos()

    menu_button_rect = pygame.Rect(1020, 640, 160, 50)
    menu_hovered = menu_button_rect.collidepoint(mouse_pos)
    menu_progress = _get_progress("menu_btn", menu_hovered)

    menu_bg = lerp_color((60, 60, 60), (40, 40, 40), menu_progress)
    menu_border = lerp_color((200, 200, 200), (255, 255, 255), menu_progress)

    inflate_amt = int(round(6 * menu_progress))
    menu_draw_rect = menu_button_rect.inflate(inflate_amt, inflate_amt)

    if menu_progress > 0.01:
        pull_x = (mouse_pos[0] - menu_button_rect.centerx) / (menu_button_rect.width / 2) * 4 * menu_progress
        pull_y = (mouse_pos[1] - menu_button_rect.centery) / (menu_button_rect.height / 2) * 4 * menu_progress
        menu_draw_rect = menu_draw_rect.move(int(round(pull_x)), int(round(pull_y)))

    pygame.draw.rect(screen, menu_bg, menu_draw_rect)
    pygame.draw.rect(screen, menu_border, menu_draw_rect, 2)

    menu_font_to_use = ui_font_hover if menu_hovered else ui_font
    menu_btn_text = menu_font_to_use.render(t("game_menu_btn", lang), True, (255, 255, 255))
    menu_btn_text_rect = menu_btn_text.get_rect(center=menu_draw_rect.center)
    screen.blit(menu_btn_text, menu_btn_text_rect)

    button_rect = pygame.Rect(1020, 700, 160, 50)
    new_hovered = button_rect.collidepoint(mouse_pos)
    new_progress = _get_progress("new_game_btn", new_hovered)

    btn_bg = lerp_color((60, 60, 60), (40, 40, 40), new_progress)
    btn_border = lerp_color((200, 200, 200), (255, 255, 255), new_progress)

    inflate_amt = int(round(6 * new_progress))
    btn_draw_rect = button_rect.inflate(inflate_amt, inflate_amt)

    if new_progress > 0.01:
        pull_x = (mouse_pos[0] - button_rect.centerx) / (button_rect.width / 2) * 4 * new_progress
        pull_y = (mouse_pos[1] - button_rect.centery) / (button_rect.height / 2) * 4 * new_progress
        btn_draw_rect = btn_draw_rect.move(int(round(pull_x)), int(round(pull_y)))

    pygame.draw.rect(screen, btn_bg, btn_draw_rect)
    pygame.draw.rect(screen, btn_border, btn_draw_rect, 2)

    btn_font_to_use = ui_font_hover if new_hovered else ui_font
    btn_text = btn_font_to_use.render(t("game_new_game_btn", lang), True, (255, 255, 255))
    btn_text_rect = btn_text.get_rect(center=btn_draw_rect.center)
    screen.blit(btn_text, btn_text_rect)

    if promotion_pending is not None:
        promo_title = small_ui_font.render(t("game_promotion_title", lang), True, (150, 95, 20))
        screen.blit(promo_title, (1020, 150))

        promo_rects = {
            "Q": pygame.Rect(1020, 200, 160, 50),
            "R": pygame.Rect(1020, 270, 160, 50),
            "B": pygame.Rect(1020, 340, 160, 50),
            "N": pygame.Rect(1020, 410, 160, 50)
        }

        for piece_type, rect in promo_rects.items():
            hovered = rect.collidepoint(mouse_pos)
            progress = _get_progress(f"promo_{piece_type}", hovered)

            promo_bg = lerp_color((60, 60, 60), (90, 90, 90), progress)
            promo_border = (255, 255, 255)

            inflate_amt = int(round(6 * progress))
            promo_draw_rect = rect.inflate(inflate_amt, inflate_amt)

            if progress > 0.01:
                pull_x = (mouse_pos[0] - rect.centerx) / (rect.width / 2) * 4 * progress
                pull_y = (mouse_pos[1] - rect.centery) / (rect.height / 2) * 4 * progress
                promo_draw_rect = promo_draw_rect.move(int(round(pull_x)), int(round(pull_y)))

            pygame.draw.rect(screen, promo_bg, promo_draw_rect)
            pygame.draw.rect(screen, promo_border, promo_draw_rect, 2)
            promo_font = ui_font_hover if hovered else ui_font
            t_surf = promo_font.render(t(f"game_promo_{piece_type}", lang), True, (255, 255, 255))
            t_rect = t_surf.get_rect(center=promo_draw_rect.center)
            screen.blit(t_surf, t_rect)

    history_title = ui_font.render(t("game_history", lang), True, TITLE_COLOR)
    screen.blit(history_title, (10, 20))

    recent_moves = move_history[-16:] if len(move_history) > 16 else move_history

    y_offset = 60
    for i, move in enumerate(recent_moves):
        move_number = len(move_history) - len(recent_moves) + i + 1

        move_text = f"{move_number}. {move}"

        text_color = TITLE_COLOR if i % 2 == 0 else (130, 125, 120)

        text_surface = small_ui_font.render(move_text, True, text_color)
        screen.blit(text_surface, (10, y_offset))
        y_offset += 30


    white_score = sum(PIECE_VALUES.get(p.upper(), 0) for p in captured_pieces if p.islower())
    black_score = sum(PIECE_VALUES.get(p.upper(), 0) for p in captured_pieces if p.isupper())

    score_text = t("game_score_equal", lang)
    if white_score > black_score:
        score_text = t("game_score_white", lang).format(n=white_score - black_score)
    elif black_score > white_score:
        score_text = t("game_score_black", lang).format(n=black_score - white_score)

    score_surface = small_ui_font.render(score_text, True, (150, 95, 20))
    screen.blit(score_surface, (10, 580))

    white_captured = [p for p in captured_pieces if p.islower()]
    black_captured = [p for p in captured_pieces if p.isupper()]

    x_off = 10
    y_off = 620
    for p in white_captured:
        text = piece_letter(p, settings["piece_style"])
        surf = small_ui_font.render(text, True, (120, 100, 85))
        if x_off + surf.get_width() > 180:
            x_off = 10
            y_off += 24
        screen.blit(surf, (x_off, y_off))
        x_off += surf.get_width() + 6

    x_off = 10
    y_off = max(660, y_off + 30)
    for p in black_captured:
        text = piece_letter(p, settings["piece_style"])
        surf = small_ui_font.render(text, True, (45, 42, 38))
        if x_off + surf.get_width() > 180:
            x_off = 10
            y_off += 24
        screen.blit(surf, (x_off, y_off))
        x_off += surf.get_width() + 6

    if not has_moves:
        overlay = pygame.Surface((BOARD_SIZE * SQUARE_SIZE, BOARD_SIZE * SQUARE_SIZE), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (BOARD_OFFSET_X, 0))

        banner_rect = pygame.Rect(350, 320, 500, 160)
        pygame.draw.rect(screen, (30, 30, 30), banner_rect, border_radius=12)
        pygame.draw.rect(screen, (255, 255, 255), banner_rect, 3, border_radius=12)

        big_title_font = heavy(56)

        if in_check:
            winner = "b" if current_turn == "w" else "w"
            title = t("game_mate", lang)
            subtitle = t("game_win_white", lang) if winner == "w" else t("game_win_black", lang)
            title_color = (255, 60, 60)
        else:
            title = t("game_stalemate", lang)
            subtitle = t("game_draw", lang)
            title_color = (255, 255, 100)

        title_surf = big_title_font.render(title, True, title_color)
        title_rect = title_surf.get_rect(center=(banner_rect.centerx, banner_rect.centery - 30))
        screen.blit(title_surf, title_rect)

        sub_surf = ui_font.render(subtitle, True, (255, 255, 255))
        sub_rect = sub_surf.get_rect(center=(banner_rect.centerx, banner_rect.centery + 40))
        screen.blit(sub_surf, sub_rect)

    pygame.display.flip()

pygame.quit()