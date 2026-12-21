PIECES = [
    {
        "key": "king",
        "name": {"ru": "Король", "en": "King"},
        "letter": "K",
        "value": None,
        "moves": {
            "ru": "На одну клетку в любом направлении.",
            "en": "One square in any direction."
        },
        "notes": {
            "ru": "Рокировка, шах, мат.",
            "en": "Castling, check, checkmate."
        },
        "pattern": {
            "moves": [
                (-1, -1), (-1, 0), (-1, 1),
                (0, -1), (0, 1),
                (1, -1), (1, 0), (1, 1),
            ],
            "captures_only": [],
        },
    },
    {
        "key": "queen",
        "name": {"ru": "Ферзь", "en": "Queen"},
        "letter": "Q",
        "value": 9,
        "moves": {
            "ru": "По вертикали, горизонтали и диагонали на любое расстояние.",
            "en": "Any distance: files, ranks, diagonals."
        },
        "notes": {
            "ru": "Сочетает ходы ладьи и слона.",
            "en": "Moves like a rook and a bishop."
        },
        "pattern": {
            "moves": [
                (-2, 0), (-1, 0), (1, 0), (2, 0),
                (0, -2), (0, -1), (0, 1), (0, 2),
                (-2, -2), (-1, -1), (1, 1), (2, 2),
                (-2, 2), (-1, 1), (1, -1), (2, -2),
            ],
            "captures_only": [],
        },
    },
    {
        "key": "rook",
        "name": {"ru": "Ладья", "en": "Rook"},
        "letter": "R",
        "value": 5,
        "moves": {
            "ru": "По вертикали и горизонтали на любое расстояние.",
            "en": "Any distance: files and ranks."
        },
        "notes": {
            "ru": "Участвует в рокировке.",
            "en": "Involved in castling."
        },
        "pattern": {
            "moves": [
                (-2, 0), (-1, 0), (1, 0), (2, 0),
                (0, -2), (0, -1), (0, 1), (0, 2),
            ],
            "captures_only": [],
        },
    },
    {
        "key": "bishop",
        "name": {"ru": "Слон", "en": "Bishop"},
        "letter": "B",
        "value": 3,
        "moves": {
            "ru": "По диагонали на любое расстояние.",
            "en": "Any distance along diagonals."
        },
        "notes": {
            "ru": "Остаётся на своём цвете клеток.",
            "en": "Stays on its square color."
        },
        "pattern": {
            "moves": [
                (-2, -2), (-1, -1), (1, 1), (2, 2),
                (-2, 2), (-1, 1), (1, -1), (2, -2),
            ],
            "captures_only": [],
        },
    },
    {
        "key": "knight",
        "name": {"ru": "Конь", "en": "Knight"},
        "letter": "N",
        "value": 3,
        "moves": {
            "ru": "Буквой \"Г\": 2+1, перепрыгивает фигуры.",
            "en": "In an L-shape: 2+1, jumps over pieces."
        },
        "notes": {
            "ru": "Меняет цвет клетки при каждом ходе.",
            "en": "Changes square color on every move."
        },
        "pattern": {
            "moves": [
                (-2, -1), (-2, 1), (-1, -2), (-1, 2),
                (1, -2), (1, 2), (2, -1), (2, 1),
            ],
            "captures_only": [],
        },
    },
    {
        "key": "pawn",
        "name": {"ru": "Пешка", "en": "Pawn"},
        "letter": "P",
        "value": 1,
        "moves": {
            "ru": "Вперед на 1 (со старта - на 2), бьёт по диагонали.",
            "en": "Forward 1 (2 from start), captures diagonally"
        },
        "notes": {
            "ru": "Превращение, взятие на проходе.",
            "en": "Promotion, en passant."
        },
        "pattern": {
            "moves": [(-1, 0)],
            "captures_only": [(-1, -1), (-1, 1)],
        },
    },
]