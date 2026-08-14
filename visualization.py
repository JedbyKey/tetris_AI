import pygame
import numpy as np

# Константы отображения
CELL_SIZE = 30                # размер клетки в пикселях
COLS = 10
VISIBLE_ROWS = 20            # сколько строк показываем (без буфера)
TOTAL_ROWS = 24
WIDTH = COLS * CELL_SIZE
HEIGHT = VISIBLE_ROWS * CELL_SIZE + 60   # + место для текста счёта

# Цвета (RGB)
COLORS = {
    0: (30, 30, 30),         # пусто
    1: (100, 100, 100),      # занято (серый)
    2: (0, 255, 0),          # текущая фигура (зелёный)
}
BACKGROUND = (10, 10, 10)
TEXT_COLOR = (255, 255, 255)


class TetrisVisualizer:
    def __init__(self, fps=30):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Tetris RL Agent")
        self.font = pygame.font.Font(None, 36)
        self.clock = pygame.time.Clock()
        self.fps = fps

    def draw(self, state: dict):
        """Отрисовывает одно состояние игры."""
        field = state['field']
        block = state['current_block']
        score = state['score']
        game_over = state['game_over']

        # Обработка событий, чтобы окно не зависало
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

        self.screen.fill(BACKGROUND)

        # Рисуем видимую часть поля (строки с 4 по 23, т.к. буфер сверху)
        for r in range(VISIBLE_ROWS):
            for c in range(COLS):
                # В поле TOTAL_ROWS=24, первые 4 строки — буфер
                value = field[r + 4][c]
                color = COLORS.get(value, (255, 255, 255))
                pygame.draw.rect(self.screen, color,
                                 (c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE))
                pygame.draw.rect(self.screen, (50, 50, 50),
                                 (c * CELL_SIZE, r * CELL_SIZE, CELL_SIZE, CELL_SIZE), 1)

        # Информация о текущей фигуре (дополнительно, не обязательно)
        if block and block['id'] != 0:
            info = f"Block: {block['id']}  Rot: {block['rotation']}  Pos: ({block['x']},{block['y']})"
        else:
            info = "No current block"

        # Отображаем счёт
        score_text = self.font.render(f"Score: {score}", True, TEXT_COLOR)
        self.screen.blit(score_text, (10, HEIGHT - 45))

        info_text = self.font.render(info, True, TEXT_COLOR)
        self.screen.blit(info_text, (10, HEIGHT - 25))

        if game_over:
            go_text = self.font.render("GAME OVER", True, (255, 0, 0))
            self.screen.blit(go_text, (WIDTH // 2 - 80, HEIGHT // 2 - 20))

        pygame.display.flip()
        self.clock.tick(self.fps)