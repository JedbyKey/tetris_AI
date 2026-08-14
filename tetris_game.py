import random
from copy import deepcopy


EXTRA_ROWS = 4
VISIBLE_ROWS = 20
TOTAL_ROWS = EXTRA_ROWS + VISIBLE_ROWS
COLS = 10


def create_field() -> list[list[int]]:
    return [[0] * COLS for _ in range(TOTAL_ROWS)]


FIELD = create_field()


BLOCK_SHAPES = {
    1: [  # I
        [(0, 0), (0, 1), (0, 2), (0, 3)],
        [(0, 2), (1, 2), (2, 2), (3, 2)],
        [(3, 0), (3, 1), (3, 2), (3, 3)],
        [(0, 1), (1, 1), (2, 1), (3, 1)]
    ],
    2: [  # J
        [(0, 0), (1, 0), (1, 1), (1, 2)],
        [(0, 1), (0, 2), (1, 1), (2, 1)],
        [(1, 0), (1, 1), (1, 2), (2, 2)],
        [(0, 1), (1, 1), (2, 0), (2, 1)]
    ],
    3: [  # L
        [(0, 2), (1, 0), (1, 1), (1, 2)],
        [(0, 1), (1, 1), (2, 1), (2, 2)],
        [(1, 0), (1, 1), (1, 2), (2, 0)],
        [(0, 0), (0, 1), (1, 1), (2, 1)]
    ],
    4: [  # O
        [(0, 0), (0, 1), (1, 0), (1, 1)],
        [(0, 0), (0, 1), (1, 0), (1, 1)],
        [(0, 0), (0, 1), (1, 0), (1, 1)],
        [(0, 0), (0, 1), (1, 0), (1, 1)]
    ],
    5: [  # S
        [(0, 1), (0, 2), (1, 0), (1, 1)],
        [(0, 1), (1, 1), (1, 2), (2, 2)],
        [(1, 1), (1, 2), (2, 0), (2, 1)],
        [(0, 0), (1, 0), (1, 1), (2, 1)]
    ],
    6: [  # T
        [(0, 1), (1, 0), (1, 1), (1, 2)],
        [(0, 1), (1, 1), (1, 2), (2, 1)],
        [(1, 0), (1, 1), (1, 2), (2, 1)],
        [(0, 1), (1, 0), (1, 1), (2, 1)]
    ],
    7: [  # Z
        [(0, 0), (0, 1), (1, 1), (1, 2)],
        [(0, 2), (1, 1), (1, 2), (2, 1)],
        [(1, 0), (1, 1), (2, 1), (2, 2)],
        [(0, 1), (1, 0), (1, 1), (2, 0)]
    ]
}



SCORE = 0
GAME_OVER = False

# current falling piece
current_block = {
    'id': 0,
    'rotation': 0,
    'x': 0,  # column
    'y': 0  # row
}

def init_game() -> None:
    """Initializes the game"""
    global SCORE, GAME_OVER, FIELD
    SCORE = 0
    GAME_OVER = False
    FIELD = create_field()
    spawn_block()


def get_cells(block=None) -> list[tuple]:
    """Return the list of coordinates (row, col) for a piece"""
    if block is None:
        block = current_block
    shape = BLOCK_SHAPES[block['id']][block['rotation']]
    return [(block['y'] + r, block['x'] + c) for (r, c) in shape]


def collides(cells: list[tuple]) -> bool:
    """Checking collisions between pieces and bounds"""
    for r, c in cells:
        if c < 0 or c >= COLS or r >= TOTAL_ROWS:
            return True
        if r >= 0 and FIELD[r][c] != 0:
            return True
    return False


def spawn_block() -> None:
    """Creates new piece in the starting position"""
    global current_block, GAME_OVER
    block_id = random.randint(1, 7)
    initial_shape = BLOCK_SHAPES[block_id][0]
    width = max(c for r, c in initial_shape) + 1
    start_x = (COLS - width) // 2
    start_y = 0
    new_block = {'id': block_id, 'rotation': 0, 'x': start_x, 'y': start_y}
    if collides(get_cells(new_block)):
        GAME_OVER = True
    else:
        current_block = new_block


def try_move(dx: int, dy: int) -> bool:
    """Tries to move piece on (dx, dy). If successfully - update current_block."""
    old_x, old_y = current_block['x'], current_block['y']
    current_block['x'] += dx
    current_block['y'] += dy
    if collides(get_cells()):
        current_block['x'], current_block['y'] = old_x, old_y
        return False
    return True


def try_rotate() -> bool:
    """Tries to rotate the piece. If successfully - updates rotation."""
    old_rotation = current_block['rotation']
    current_block['rotation'] = (old_rotation + 1) % 4
    if collides(get_cells()):
        current_block['rotation'] = old_rotation
        return False
    return True


def apply_moves(moves: list[int]) -> None:
    """Applies moves to the current piece"""
    for move in moves:
        if move == 1:
            try_move(-1, 0)
        elif move == 2:
            try_move(1, 0)
        elif move == 3:
            try_rotate()


def hard_drop() -> None:
    """Instantly drops the piece down to the collision and locks it on the field."""
    while try_move(0, 1):
        pass

    for r, c in get_cells():
        if 0 <= r < TOTAL_ROWS:
            FIELD[r][c] = 1


def burn_lines() -> None:
    """Burns lines, adds points to the total score"""
    global SCORE, FIELD
    full_rows = []
    for r in range(TOTAL_ROWS):
        if all(FIELD[r][c] == 1 for c in range(COLS)):
            full_rows.append(r)
    if not full_rows:
        return

    new_field = [row for i, row in enumerate(FIELD) if i not in full_rows]
    empty_row = [0] * COLS
    for _ in range(len(full_rows)):
        new_field.insert(0, empty_row[:])
    FIELD = new_field

    lines_cleared = len(full_rows)
    score_map = {1: 40, 2: 100, 3: 300, 4: 1200}
    SCORE += score_map.get(lines_cleared, 0)

def check_game_over() -> None:
    global FIELD, GAME_OVER, TOTAL_ROWS, COLS
    for i in range(20, TOTAL_ROWS + 1):
        for j in range(COLS):
            if FIELD[TOTAL_ROWS - i][j] == 1:
                GAME_OVER = True

def drop(moves: list[int]) -> None:
    """Applies moves, drops piece, burns lines"""
    global current_block
    apply_moves(moves)
    hard_drop()
    burn_lines()
    check_game_over()
    current_block = None


# def game_step() -> None:
#     """One full game step. If current piece doesn't exist - creates the new one"""
#     global current_block
#     if current_block is None or current_block.get('id') == 0:
#         current_block = {'id': 0, 'rotation': 0, 'x': 0, 'y': 0}
#         spawn_block()

def game_iteration(moves: list[int]) -> None:
    drop(moves)
    if GAME_OVER:
        return
    spawn_block()



# def game(moves: list[int]) -> int:
#     """Main cycle of the game, return total score"""
#     global GAME_OVER, current_block
#     global FIELD, SCORE
#     FIELD = create_field()
#     SCORE = 0
#     GAME_OVER = False
#     current_block = None
#
#     while not GAME_OVER:
#         game_iteration(moves)
#
#     print(SCORE)
#     return SCORE


def get_state() -> dict:
    """
    Returns copy of field and information about current piece
    Field: TOTAL_ROWS x COLS, where 0 - empty, 1 - filled, 2 - current piece
    """
    state_field = deepcopy(FIELD)
    return {
        'field': state_field,
        'score': SCORE,
        'current_block': current_block,
        'game_over': GAME_OVER
    }
