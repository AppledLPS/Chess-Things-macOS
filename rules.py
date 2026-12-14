def is_valid_pawn_move(board, start_row, start_col, end_row, end_col, piece,
                       en_passant_target):
    if piece == "P":
        direction = -1
    else:
        direction = 1

    if start_col == end_col:
        if end_row == start_row + direction:
            if board[end_row][end_col] is None:
                return True
        elif end_row == start_row + (2 * direction):
            if (piece == "P" and start_row == 6) or (piece == "p" and start_row == 1):
                middle_row = start_row + direction
                if board[middle_row][end_col] is None and board[end_row][end_col] is None:
                    return True

        return False

    if abs(start_col - end_col) == 1 and end_row == start_row + direction:
        target_piece = board[end_row][end_col]
        if target_piece is not None:
            if piece.isupper() != target_piece.isupper():
                return True
        elif en_passant_target is not None:
            if end_row == en_passant_target[0] and end_col == en_passant_target[1]:
                return True
        return False

    return False

def is_valid_knight_move(board, start_row, start_col, end_row, end_col, piece):
    row_diff = abs(start_row - end_row)
    col_diff = abs(start_col - end_col)

    if (row_diff == 2 and col_diff == 1) or (row_diff == 1 and col_diff == 2):
        target_piece = board[end_row][end_col]

        if target_piece is None:
            return True

        if piece.isupper() != target_piece.isupper():
            return True

    return False

def is_valid_bishop_move(board, start_row, start_col, end_row, end_col, piece):
    row_diff = abs(start_row - end_row)
    col_diff = abs(start_col - end_col)

    if row_diff != col_diff:
        return False

    row_step = 1 if end_row > start_row else -1
    col_step = 1 if end_col > start_col else -1

    current_row = start_row + row_step
    current_col = start_col + col_step

    while current_row != end_row and current_col != end_col:
        if board[current_row][current_col] is not None:
            return False
        current_row += row_step
        current_col += col_step

    target_piece = board[end_row][end_col]
    if target_piece is None:
        return True
    elif piece.isupper() != target_piece.isupper():
        return True
    else:
        return False

def is_valid_rook_move(board, start_row, start_col, end_row, end_col, piece):
    if start_row != end_row and start_col != end_col:
        return False

    row_step = 0
    if end_row > start_row:
        row_step = 1
    elif end_row < start_row:
        row_step = -1

    col_step = 0
    if end_col > start_col:
        col_step = 1
    elif end_col < start_col:
        col_step = -1

    current_row = start_row + row_step
    current_col = start_col + col_step

    while current_row != end_row or current_col != end_col:
        if board[current_row][current_col] is not None:
            return False
        current_row += row_step
        current_col += col_step

    target_piece = board[end_row][end_col]
    if target_piece is None:
        return True
    elif piece.isupper() != target_piece.isupper():
        return True
    else:
        return False

def is_valid_queen_move(board, start_row, start_col, end_row, end_col, piece):
    if is_valid_rook_move(board, start_row, start_col, end_row, end_col, piece):
        return True

    if is_valid_bishop_move(board, start_row, start_col, end_row, end_col, piece):
        return True

    return False

def is_valid_king_move(board, start_row, start_col, end_row, end_col, piece):
    row_diff = abs(start_row - end_row)
    col_diff = abs(start_col - end_col)

    if row_diff <= 1 and col_diff <= 1 and (row_diff + col_diff > 0):
        target_piece = board[end_row][end_col]

        if target_piece is None:
            return True
        elif piece.isupper() != target_piece.isupper():
            return True
        else:
            return False

    return False

def is_square_attacked(board, target_row, target_col, attacker_color):
    for row in range(8):
        for col in range(8):
            piece = board[row][col]

            if piece is None:
                continue

            is_white = piece.isupper()
            if attacker_color == "w" and not is_white:
                continue
            if attacker_color == "b" and is_white:
                continue

            if piece == "P" or piece == "p":
                direction = -1 if piece == "P" else 1
                if row + direction == target_row and abs(col - target_col) == 1:
                    return True

            elif piece == "N" or piece == "n":
                if is_valid_knight_move(board, row, col, target_row, target_col, piece):
                    return True
            elif piece == "B" or piece == "b":
                if is_valid_bishop_move(board, row, col, target_row, target_col, piece):
                    return True
            elif piece == "R" or piece == "r":
                if is_valid_rook_move(board, row, col, target_row, target_col, piece):
                    return True
            elif piece == "Q" or piece == "q":
                if is_valid_queen_move(board, row, col, target_row, target_col, piece):
                    return True
            elif piece == "K" or piece == "k":
                if is_valid_king_move(board, row, col, target_row, target_col, piece):
                    return True
    return False

def get_attackers(board, target_row, target_col, attacker_color):
    attackers = []

    for row in range(8):
        for col in range(8):
            piece = board[row][col]

            if piece is None:
                continue

            is_white = piece.isupper()
            if attacker_color == "w" and not is_white:
                continue
            if attacker_color == "b" and is_white:
                continue

            if piece == "P" or piece == "p":
                direction = -1 if piece == "P" else 1
                if row + direction == target_row and abs(col - target_col) == 1:
                    attackers.append((row, col))

            elif piece == "N" or piece == "n":
                if is_valid_knight_move(board, row, col, target_row, target_col, piece):
                    attackers.append((row, col))
            elif piece == "B" or piece == "b":
                if is_valid_bishop_move(board, row, col, target_row, target_col, piece):
                    attackers.append((row, col))
            elif piece == "R" or piece == "r":
                if is_valid_rook_move(board, row, col, target_row, target_col, piece):
                    attackers.append((row, col))
            elif piece == "Q" or piece == "q":
                if is_valid_queen_move(board, row, col, target_row, target_col, piece):
                    attackers.append((row, col))
            elif piece == "K" or piece == "k":
                if is_valid_king_move(board, row, col, target_row, target_col, piece):
                    attackers.append((row, col))
    return attackers

def find_king(board, color):
    king_symbol = "K" if color == "w" else "k"

    for row in range(8):
        for col in range(8):
            if board[row][col] == king_symbol:
                return row, col

    return None

def is_in_check(board, color):

    king_pos = find_king(board, color)
    if king_pos is None:
        return False

    king_row, king_col = king_pos

    enemy_color = "b" if color == "w" else "w"

    return is_square_attacked(board, king_row, king_col, enemy_color)

def is_move_legal(board, start_row, start_col, end_row, end_col, piece, moved_pieces,
                  en_passant_target):
    is_basic_valid = False
    if piece == "P" or piece == "p":
        is_basic_valid = is_valid_pawn_move(board, start_row, start_col, end_row, end_col, piece, en_passant_target)
    elif piece == "N" or piece == "n":
        is_basic_valid = is_valid_knight_move(board, start_row, start_col, end_row, end_col, piece)
    elif piece == "B" or piece == "b":
        is_basic_valid = is_valid_bishop_move(board, start_row, start_col, end_row, end_col, piece)
    elif piece == "R" or piece == "r":
        is_basic_valid = is_valid_rook_move(board, start_row, start_col, end_row, end_col, piece)
    elif piece == "Q" or piece == "q":
        is_basic_valid = is_valid_queen_move(board, start_row, start_col, end_row, end_col, piece)
    elif piece == "K" or piece == "k":
        if abs(start_col - end_col) == 2:
            is_basic_valid = is_valid_castling(board, start_row, start_col, end_row, end_col, piece, moved_pieces)
        else:
            is_basic_valid = is_valid_king_move(board, start_row, start_col, end_row, end_col, piece)

    if not is_basic_valid:
        return False

    temp_board = [row[:] for row in board]

    if (piece == "P" or piece == "p") and board[end_row][end_col] is None and start_col != end_col:
        temp_board[start_row][end_col] = None

    temp_board[end_row][end_col] = piece
    temp_board[start_row][start_col] = None

    my_color = "w" if piece.isupper() else "b"

    if is_in_check(temp_board, my_color):
        return False

    return True

def has_any_legal_moves(board, color, moved_pieces, en_passant_target):
    for row in range(8):
        for col in range(8):
            piece = board[row][col]

            if piece is None:
                continue

            is_white = piece.isupper()
            if color == "w" and not is_white:
                continue
            if color == "b" and is_white:
                continue

            for end_row in range(8):
                for end_col in range(8):
                    if is_move_legal(board, row, col, end_row, end_col, piece, moved_pieces, en_passant_target):
                        return True

    return False

def is_valid_castling(board, start_row, start_col, end_row, end_col, piece, moved_pieces):
    if piece != "K" and piece != "k":
        return False
    if start_row != end_row or abs(start_col - end_col) != 2:
        return False

    if (piece == "K" and start_row != 7) or (piece == "k" and start_row != 0):
        return False
    if (start_row, start_col) in moved_pieces:
        return False

    if end_col == 6:
        rook_col = 7
        empty_cols = [5, 6]
    elif end_col == 2:
        rook_col = 0
        empty_cols = [1, 2, 3]
    else:
        return False

    rook_piece = "R" if piece == "K" else "r"
    if board[start_row][rook_col] != rook_piece:
        return False
    if (start_row, rook_col) in moved_pieces:
        return False

    for c in empty_cols:
        if board[start_row][c] is not None:
            return False

    enemy_color = "b" if piece == "K" else "w"

    pass_col = 5 if end_col == 6 else 3

    if is_square_attacked(board, start_row, start_col, enemy_color):
        return False
    if is_square_attacked(board, start_row, pass_col, enemy_color):
        return False

    return True