import pygame
import math

from settings import *
from rules import *
from board import get_initial_board

pygame.init()

screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Chess Things")

board = get_initial_board()

font = pygame.font.SysFont("SF-Pro-Rounded-Heavy", 60)
ui_font = pygame.font.SysFont("SF-Pro-Rounded-SemiBold", 30)
small_ui_font = pygame.font.SysFont("SF-Pro-Rounded-SemiBold", 20)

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
        return f"{chr(97 + same_col)}{8 - same_row}"

def draw_game(screen, board, selected_square, current_turn, moved_pieces, en_passant_target):
    in_check = is_in_check(board, current_turn)
    king_pos = find_king(board, current_turn)

    attackers = []
    if in_check and king_pos is not None:
        enemy_color = "b" if current_turn == "w" else "w"
        king_row, king_col = king_pos
        attackers = get_attackers(board, king_row, king_col, enemy_color)

    capture_targets = []

    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            is_capture_target = False
            if (row + col) % 2 == 0:
                color = LIGHT_COLOR
            else:
                color = DARK_COLOR

            x = col * SQUARE_SIZE + BOARD_OFFSET_X
            y = row * SQUARE_SIZE

            pygame.draw.rect(screen, color, (x, y, SQUARE_SIZE, SQUARE_SIZE))

            if selected_square is not None:
                start_row, start_col = selected_square
                selected_piece = board[start_row][start_col]

                is_valid_move = is_move_legal(board, start_row, start_col, row, col, selected_piece, moved_pieces,
                                              en_passant_target)

                if is_valid_move:
                    if board[row][col] is None:
                        pygame.draw.circle(screen, (100, 255, 100),
                                           (x + SQUARE_SIZE // 2, y + SQUARE_SIZE // 2), 15)
                    else:
                        capture_targets.append((row, col))

    if in_check and king_pos is not None:
        king_row, king_col = king_pos

        king_cx = king_col * SQUARE_SIZE + SQUARE_SIZE // 2 + BOARD_OFFSET_X
        king_cy = king_row * SQUARE_SIZE + SQUARE_SIZE // 2

        for atk_row, atk_col in attackers:
            atk_cx = atk_col * SQUARE_SIZE + SQUARE_SIZE // 2 + BOARD_OFFSET_X
            atk_cy = atk_row * SQUARE_SIZE + SQUARE_SIZE // 2

            distance = math.hypot(king_cx - atk_cx, king_cy - atk_cy)

            steps = int(distance)
            if steps == 0:
                continue

            for i in range(steps):
                x1 = atk_cx + (king_cx - atk_cx) * (i / steps)
                y1 = atk_cy + (king_cy - atk_cy) * (i / steps)

                x2 = atk_cx + (king_cx - atk_cx) * ((i + 1) / steps)
                y2 = atk_cy + (king_cy - atk_cy) * ((i + 1) / steps)

                t = i / steps
                r = 255
                g = int(150 - (150 * t))
                b = int(150 - (150 * t))

                pygame.draw.line(screen, (r, g, b), (x1, y1), (x2, y2), 5)

    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            piece = board[row][col]
            if piece is not None:
                x = col * SQUARE_SIZE + BOARD_OFFSET_X
                y = row * SQUARE_SIZE
                center_x = x + SQUARE_SIZE // 2
                center_y = y + SQUARE_SIZE // 2
                radius = (SQUARE_SIZE // 2) - 5

                if piece.isupper():
                    fill_color = (255, 255, 255)
                    outline_color = (0, 0, 0)
                    text_color = (0, 0, 0)
                else:
                    fill_color = (0, 0, 0)
                    outline_color = (255, 255, 255)
                    text_color = (255, 255, 255)

                outline_width = 6

                if (row, col) in attackers:
                    outline_color = (255, 150, 150)
                    outline_width = 8

                if (row, col) in capture_targets:
                    outline_color = (255, 215, 0)
                    outline_width = 8

                if in_check and king_pos == (row, col):
                    outline_color = (255, 0, 0)
                    outline_width = 8

                if selected_square == (row, col):
                    outline_color = (100, 255, 100)
                    outline_width = 8

                pygame.draw.circle(screen, fill_color, (center_x, center_y), radius)
                pygame.draw.circle(screen, outline_color, (center_x, center_y), radius, outline_width)

                text_surface = font.render(piece.upper(), True, text_color)
                text_rect = text_surface.get_rect(center=(center_x, center_y))
                screen.blit(text_surface, text_rect)

def handle_click(board, row, col, selected_square, current_turn, promotion_pending,
                 moved_pieces, en_passant_target, move_history, captured_pieces):
    if promotion_pending is not None:
        return selected_square, current_turn, promotion_pending, en_passant_target

    if row < 0 or row >= BOARD_SIZE or col < 0 or col >= BOARD_SIZE:
        return selected_square, current_turn, promotion_pending, en_passant_target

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

    return selected_square, current_turn, promotion_pending, en_passant_target

running = True
selected_square = None
current_turn = "w"
promotion_pending = None
moved_pieces = set()
en_passant_target = None
move_history = []
captured_pieces = []

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                mouse_x, mouse_y = event.pos

                button_rect = pygame.Rect(1020, 700, 160, 50)

                if button_rect.collidepoint(mouse_x, mouse_y):
                    board = get_initial_board()
                    selected_square = None
                    current_turn = "w"
                    promotion_pending = None
                    moved_pieces.clear()
                    en_passant_target = None
                    move_history.clear()
                    captured_pieces.clear()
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
                elif BOARD_OFFSET_X <= mouse_x < BOARD_OFFSET_X + 800:
                    col = (mouse_x - BOARD_OFFSET_X) // SQUARE_SIZE
                    row = mouse_y // SQUARE_SIZE
                    selected_square, current_turn, promotion_pending, en_passant_target = handle_click(
                        board, row, col, selected_square, current_turn, promotion_pending, moved_pieces,
                        en_passant_target, move_history, captured_pieces
                    )

    screen.fill((0, 0, 0))

    pygame.draw.rect(screen, (40, 40, 40), (0, 0, 200, 800))
    pygame.draw.rect(screen, (40, 40, 40), (1000, 0, 200, 800))

    draw_game(screen, board, selected_square, current_turn, moved_pieces, en_passant_target)

    if current_turn == "w":
        turn_text = "Ход: Белые"
        turn_color = (255, 255, 255)
    else:
        turn_text = "Ход: Черные"
        turn_color = (150, 150, 150)

    text_surface = ui_font.render(turn_text, True, turn_color)
    screen.blit(text_surface, (1020, 50))

    check_text = ""
    check_color = (255, 50, 50)

    has_moves = has_any_legal_moves(board, current_turn, moved_pieces, en_passant_target)
    in_check = is_in_check(board, current_turn)

    color_name = "Белым" if current_turn == "w" else "Черным"

    if not has_moves:
        if in_check:
            check_text = f"Мат {color_name}"
            check_color = (255, 50, 50)
        else:
            check_text = f"Пат! Ничья"
            check_color = (255, 255, 0)
    elif in_check:
        check_text = f"Шах {color_name}"
        check_color = (255, 50, 50)

    check_surface = ui_font.render(check_text, True, check_color)
    screen.blit(check_surface, (1020, 100))

    button_rect = pygame.Rect(1020, 700, 160, 50)
    pygame.draw.rect(screen, (60, 60, 60), button_rect)
    pygame.draw.rect(screen, (200, 200, 200), button_rect, 2)

    btn_text = ui_font.render("Новая игра", True, (255, 255, 255))
    btn_text_rect = btn_text.get_rect(center=button_rect.center)
    screen.blit(btn_text, btn_text_rect)

    if promotion_pending is not None:
        promo_title = small_ui_font.render("Выбор фигуры:", True, (255, 255, 0))
        screen.blit(promo_title, (1020, 150))

        promo_rects = {
            "Ферзь": pygame.Rect(1020, 200, 160, 50),
            "Ладья": pygame.Rect(1020, 270, 160, 50),
            "Слон": pygame.Rect(1020, 340, 160, 50),
            "Конь": pygame.Rect(1020, 410, 160, 50),
        }

        for text, rect in promo_rects.items():
            pygame.draw.rect(screen, (60, 60, 60), rect)
            pygame.draw.rect(screen, (255, 255, 255), rect, 2)
            t_surf = ui_font.render(text, True, (255, 255, 255))
            t_rect = t_surf.get_rect(center=rect.center)
            screen.blit(t_surf, t_rect)

    history_title = ui_font.render("История:", True, (255, 255, 255))
    screen.blit(history_title, (10, 20))

    recent_moves = move_history[-16:] if len(move_history) > 16 else move_history

    y_offset = 60
    for i, move in enumerate(recent_moves):
        move_number = len(move_history) - len(recent_moves) + i + 1

        move_text = f"{move_number}. {move}"

        text_color = (255, 255, 255) if i % 2 == 0 else (150, 150, 150)

        text_surface = small_ui_font.render(move_text, True, text_color)
        screen.blit(text_surface, (10, y_offset))
        y_offset += 30

    piece_values = {
        "P": 1,
        "N": 3,
        "B": 3,
        "R": 5,
        "Q": 9,
        "K": 0
    }
    white_score = sum(piece_values.get(p.upper(), 0) for p in captured_pieces if p.islower())
    black_score = sum(piece_values.get(p.upper(), 0) for p in captured_pieces if p.isupper())

    score_text = "Перевес: 0"
    if white_score > black_score:
        score_text = f"Перевес: +{white_score - black_score} (Белые)"
    elif black_score > white_score:
        score_text = f"Перевес: +{black_score - white_score} (Черные)"

    score_surface = small_ui_font.render(score_text, True, (255, 255, 0))
    screen.blit(score_surface, (10, 580))

    white_captured = [p for p in captured_pieces if p.islower()]
    black_captured = [p for p in captured_pieces if p.isupper()]

    x_off = 10
    y_off = 620
    for p in white_captured:
        surf = small_ui_font.render(p.upper(), True, (130, 130, 130))
        screen.blit(surf, (x_off, y_off))
        x_off += 20
        if x_off > 180:
            x_off = 10
            y_off += 20

    x_off = 10
    y_off = 660
    for p in black_captured:
        surf = small_ui_font.render(p.upper(), True, (255, 255, 255))
        screen.blit(surf, (x_off, y_off))
        x_off += 20
        if x_off > 180:
            x_off = 10
            y_off += 20

    pygame.display.flip()

pygame.quit()