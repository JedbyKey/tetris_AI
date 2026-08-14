import copy
import random
from multiprocessing import Pool
import csv

import numpy as np
from tetris_game import (
    get_state, game_iteration, init_game,
    BLOCK_SHAPES, TOTAL_ROWS, COLS
)

# from visualization import TetrisVisualizer

def _get_cells(block: dict) -> list[tuple[int, int]]:
    """Returns cells that are occupied with the given block"""
    shape = BLOCK_SHAPES[block['id']][block['rotation']]
    return [(block['y'] + r, block['x'] + c) for (r, c) in shape]


def _collides(width: int, height: int, cells: list[tuple[int, int]], field: list[list[int]]) -> bool:
    """Checks if given cells are collides with either bounds of field or already occupied cells"""
    for t in cells:
        if t[1] < 0 or t[1] >= width or t[0] >= height:
            return True
        if t[0] >= 0 and field[t[0]][t[1]] == 1:
            return True
    return False


def get_legal_actions(current_piece: dict, width: int, height: int, field: list[list[int]]) -> list[tuple[int, int]]:
    """Returns list of legal moves before drop for the given piece"""
    actions = []
    block = copy.deepcopy(current_piece)
    for rot in range(4):
        for x in range(-10, 11):
            block['rotation'] = rot
            block['x'] = x
            if not _collides(width, height, _get_cells(block), field):
                actions.append((x, rot))
    return actions


def _count_holes(width: int, height: int, field: list[list[int]]) -> int:
    holes = 0
    for col in range(width):
        block_found = False
        for row in range(height):
            if field[row][col] == 1:
                block_found = True
            elif block_found:
                holes += 1
    return holes


def try_drop(current_piece: dict, width: int, height: int, field: list[list[int]], x: int, r: int) -> tuple[list[list[int]], int]:

    piece = copy.deepcopy(current_piece)
    piece['rotation'] = r
    piece['x'] = x
    ffield = copy.deepcopy(field)
    while not _collides(width, height, _get_cells(piece), ffield):
        piece['y'] += 1
    piece['y'] -= 1
    for x1, y1 in _get_cells(piece):
        ffield[x1][y1] = 1

    cnt_burnt = 0

    for row in ffield:
        if all(row[col] == 1 for col in range(width)):
            cnt_burnt += 1

    new_field = [[0] * width for _ in range(cnt_burnt)]


    for row in ffield:
        if not all(row[col] == 1 for col in range(width)):
            new_field.append(row)

    return new_field, cnt_burnt


def find_max_height(width: int, height: int, field: list[list[int]]) -> int:
    for r in range(height):
        for c in range(width):
            if field[r][c] == 1:
                return height - r
    return 0


def find_delta_height(width: int, height: int, field: list[list[int]]) -> int:
    mx = 0
    heights = []
    for c in range(width):
        for r in range(height):
            if field[r][c] == 1:
                mx = max(mx, r)
                heights.append(r)
                break
        if len(heights) <= c:
            heights.append(0)
    return mx - np.mean(heights)

def measure_state(width: int, height: int, field: list[list[int]], weights: list[float]) -> float:
    return weights[0] * _count_holes(width, height, field) + weights[1] * find_max_height(width, height, field) + weights[2] * find_delta_height(width, height, field)


def find_best_move(current_piece: dict, width: int, height: int, field: list[list[int]], weights: list[float]) -> tuple[int, int]:
    all_actions = get_legal_actions(current_piece, width, height, field)
    best_score = -1000000
    last_score = measure_state(width, height, copy.deepcopy(field), weights)
    best_move = (0, 0)
    for t in all_actions:
        new_field, burnt = try_drop(current_piece, width, height, field, t[0], t[1])
        score = measure_state(width, height, new_field, weights) + weights[3] * burnt
        if (score - last_score) > best_score:
            best_score = score - last_score
            best_move = (t[0] - 3, t[1])
    return best_move



# HOLES_COEFFICIENT = -25
# MAX_HEIGHT_COEFFICIENT = -7
# DELTA_COEFFICIENT = -35


def play_game(weights: list[float], render=False) -> int:
    init_game()
    #ts = TetrisVisualizer(10)
    state = get_state()
    # if render:
    #     ts.draw(state)
    while not state['game_over']:
        best_move = find_best_move(state['current_block'], COLS, TOTAL_ROWS, state['field'], weights)
        moves = []
        for _ in range(best_move[1]):
            moves.append(3)
        if best_move[0] > 0:
            for _ in range(best_move[0]):
                moves.append(2)
        else:
            for _ in range(-best_move[0]):
                moves.append(1)

        game_iteration(moves)
        state = get_state()

        # if render:
        #     ts.draw(state)


    print("GAME OVER", state['score'])
    return state['score']



def measure_model(weights: list[float], episodes_count: int) -> np.floating:
    scores = []
    for _ in range(episodes_count):
        scores.append(play_game(weights))
    return np.mean(scores)


def measure_model_wrapper(args):
    weights, episodes_count = args
    return measure_model(weights, episodes_count)


def add(a: list[float], b: list[float]) -> list[float]:
    res = []
    for i in range(len(a)):
        res.append(a[i] + b[i])
    return res


def mult(alpha: float, a: list[float]) -> list[float]:
    res = []
    for x in a:
        res.append(alpha * x)
    return res


def save_progress(population: list[list[float]]) -> None:
    with open("parameters.csv", 'w', newline='') as f:
        writer = csv.writer(f)
        for ind in population:
            writer.writerow(ind)

def load_progress() -> list[list[float]]:
    try:
        with open("parameters.csv", 'r') as f:
            reader = csv.reader(f)
            return [[float(x) for x in row] for row in reader if row]
    except (FileNotFoundError, ValueError):
        return []

def genetic_algorithm(population_size=50, generations=100, elite_ratio=0.2,
                      mutation_std=1.0, episodes_count=10, crossover_rate=0.7) -> None:
    population = load_progress()
    if not population:
        population = [[random.uniform(-100, 100) for _ in range(4)] for _ in range(population_size)]
    else:
        population = population[:population_size]
        while len(population) < population_size:
            population.append([random.uniform(-100, 100) for _ in range(4)])

    for gen in range(generations):
        with Pool(processes=4) as pool:
            args_list = [(ind, episodes_count) for ind in population]
            fitnesses = pool.map(measure_model_wrapper, args_list)

        sorted_idx = np.argsort(fitnesses)[::-1]
        elite_count = max(2, int(population_size * elite_ratio))
        print(f"Gen {gen}: {fitnesses[sorted_idx[0]]:.1f} | {population[sorted_idx[0]]}")
        save_progress(population)

        new_population = [population[sorted_idx[i]].copy() for i in range(elite_count)]

        while len(new_population) < population_size:
            p1 = population[random.choice(sorted_idx[:elite_count])]
            p2 = population[random.choice(sorted_idx[:elite_count])]
            if random.random() < crossover_rate:
                alpha = random.uniform(0.2, 0.8)
                c1 = [alpha*a + (1-alpha)*b for a,b in zip(p1,p2)]
                c2 = [(1-alpha)*a + alpha*b for a,b in zip(p1,p2)]
            else:
                c1, c2 = p1.copy(), p2.copy()
            c1 = np.clip([x + np.random.normal(0, mutation_std) for x in c1], -100, 100).tolist()
            c2 = np.clip([x + np.random.normal(0, mutation_std) for x in c2], -100, 100).tolist()
            new_population.append(c1)
            if len(new_population) < population_size:
                new_population.append(c2)

        population = new_population

    save_progress(population)


if __name__ == '__main__':
    genetic_algorithm()

