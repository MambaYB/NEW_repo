import random
import sys

import pygame


CELL_SIZE = 30
GRID_WIDTH = 10
GRID_HEIGHT = 20
SIDE_PANEL = 180

WINDOW_WIDTH = GRID_WIDTH * CELL_SIZE + SIDE_PANEL
WINDOW_HEIGHT = GRID_HEIGHT * CELL_SIZE

FPS = 60
DROP_EVENT = pygame.USEREVENT + 1
INITIAL_DROP_MS = 500
MIN_DROP_MS = 120

BLACK = (18, 18, 18)
GRAY = (40, 40, 40)
WHITE = (230, 230, 230)

COLORS = [
    (0, 240, 240),   # I
    (0, 0, 240),     # J
    (240, 160, 0),   # L
    (240, 240, 0),   # O
    (0, 240, 0),     # S
    (160, 0, 240),   # T
    (240, 0, 0),     # Z
]

SHAPES = [
    [[1, 1, 1, 1]],  # I
    [[1, 0, 0], [1, 1, 1]],  # J
    [[0, 0, 1], [1, 1, 1]],  # L
    [[1, 1], [1, 1]],  # O
    [[0, 1, 1], [1, 1, 0]],  # S
    [[0, 1, 0], [1, 1, 1]],  # T
    [[1, 1, 0], [0, 1, 1]],  # Z
]


def rotate_clockwise(shape):
    return [list(row) for row in zip(*shape[::-1])]


class Tetromino:
    def __init__(self, shape_index):
        self.shape = [row[:] for row in SHAPES[shape_index]]
        self.color = COLORS[shape_index]
        self.x = GRID_WIDTH // 2 - len(self.shape[0]) // 2
        self.y = 0


class Tetris:
    def __init__(self):
        self.board = [[None for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
        self.score = 0
        self.lines = 0
        self.level = 1
        self.game_over = False

        self.current = self._new_piece()
        self.next_piece = self._new_piece()

    def _new_piece(self):
        return Tetromino(random.randint(0, len(SHAPES) - 1))

    def _is_valid(self, piece, dx=0, dy=0, rotated_shape=None):
        shape = rotated_shape if rotated_shape is not None else piece.shape
        for y, row in enumerate(shape):
            for x, cell in enumerate(row):
                if not cell:
                    continue
                nx = piece.x + x + dx
                ny = piece.y + y + dy
                if nx < 0 or nx >= GRID_WIDTH or ny >= GRID_HEIGHT:
                    return False
                if ny >= 0 and self.board[ny][nx] is not None:
                    return False
        return True

    def move(self, dx):
        if not self.game_over and self._is_valid(self.current, dx=dx):
            self.current.x += dx

    def rotate(self):
        if self.game_over:
            return
        new_shape = rotate_clockwise(self.current.shape)
        if self._is_valid(self.current, rotated_shape=new_shape):
            self.current.shape = new_shape

    def soft_drop(self):
        if self.game_over:
            return
        if self._is_valid(self.current, dy=1):
            self.current.y += 1
        else:
            self._lock_piece()

    def hard_drop(self):
        if self.game_over:
            return
        while self._is_valid(self.current, dy=1):
            self.current.y += 1
        self._lock_piece()

    def _lock_piece(self):
        for y, row in enumerate(self.current.shape):
            for x, cell in enumerate(row):
                if cell:
                    bx = self.current.x + x
                    by = self.current.y + y
                    if 0 <= by < GRID_HEIGHT:
                        self.board[by][bx] = self.current.color

        cleared = self._clear_lines()
        if cleared:
            self.score += [0, 100, 300, 500, 800][cleared] * self.level
            self.lines += cleared
            self.level = self.lines // 10 + 1

        self.current = self.next_piece
        self.next_piece = self._new_piece()

        if not self._is_valid(self.current):
            self.game_over = True

    def _clear_lines(self):
        new_board = [row for row in self.board if any(cell is None for cell in row)]
        cleared = GRID_HEIGHT - len(new_board)
        while len(new_board) < GRID_HEIGHT:
            new_board.insert(0, [None for _ in range(GRID_WIDTH)])
        self.board = new_board
        return cleared

    def get_drop_interval(self):
        return max(MIN_DROP_MS, INITIAL_DROP_MS - (self.level - 1) * 30)


def draw_grid(surface):
    for x in range(GRID_WIDTH + 1):
        pygame.draw.line(
            surface, GRAY, (x * CELL_SIZE, 0), (x * CELL_SIZE, GRID_HEIGHT * CELL_SIZE), 1
        )
    for y in range(GRID_HEIGHT + 1):
        pygame.draw.line(
            surface, GRAY, (0, y * CELL_SIZE), (GRID_WIDTH * CELL_SIZE, y * CELL_SIZE), 1
        )


def draw_board(surface, game):
    for y, row in enumerate(game.board):
        for x, color in enumerate(row):
            if color is None:
                continue
            rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
            pygame.draw.rect(surface, color, rect)
            pygame.draw.rect(surface, BLACK, rect, 1)


def draw_piece(surface, piece):
    for y, row in enumerate(piece.shape):
        for x, cell in enumerate(row):
            if not cell:
                continue
            rect = pygame.Rect(
                (piece.x + x) * CELL_SIZE, (piece.y + y) * CELL_SIZE, CELL_SIZE, CELL_SIZE
            )
            pygame.draw.rect(surface, piece.color, rect)
            pygame.draw.rect(surface, BLACK, rect, 1)


def draw_next_piece(surface, piece, font):
    label = font.render("Next", True, WHITE)
    surface.blit(label, (GRID_WIDTH * CELL_SIZE + 20, 30))
    for y, row in enumerate(piece.shape):
        for x, cell in enumerate(row):
            if not cell:
                continue
            rect = pygame.Rect(
                GRID_WIDTH * CELL_SIZE + 30 + x * CELL_SIZE,
                70 + y * CELL_SIZE,
                CELL_SIZE,
                CELL_SIZE,
            )
            pygame.draw.rect(surface, piece.color, rect)
            pygame.draw.rect(surface, BLACK, rect, 1)


def draw_text_info(surface, game, font):
    score_text = font.render(f"Score: {game.score}", True, WHITE)
    level_text = font.render(f"Level: {game.level}", True, WHITE)
    line_text = font.render(f"Lines: {game.lines}", True, WHITE)
    surface.blit(score_text, (GRID_WIDTH * CELL_SIZE + 20, 200))
    surface.blit(level_text, (GRID_WIDTH * CELL_SIZE + 20, 240))
    surface.blit(line_text, (GRID_WIDTH * CELL_SIZE + 20, 280))

    tips = [
        "Left/Right: move",
        "Up: rotate",
        "Down: soft drop",
        "Space: hard drop",
        "R: restart",
        "Esc: quit",
    ]
    for i, text in enumerate(tips):
        tip_surface = font.render(text, True, WHITE)
        surface.blit(tip_surface, (GRID_WIDTH * CELL_SIZE + 20, 350 + i * 28))


def draw_game_over(surface, font):
    text = font.render("Game Over! Press R", True, (255, 80, 80))
    rect = text.get_rect(center=(GRID_WIDTH * CELL_SIZE // 2, WINDOW_HEIGHT // 2))
    surface.blit(text, rect)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Tetris")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Arial", 22)

    game = Tetris()
    pygame.time.set_timer(DROP_EVENT, game.get_drop_interval())

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)

            if event.type == DROP_EVENT:
                game.soft_drop()
                pygame.time.set_timer(DROP_EVENT, game.get_drop_interval())

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit(0)
                if event.key == pygame.K_r:
                    game = Tetris()
                    pygame.time.set_timer(DROP_EVENT, game.get_drop_interval())
                if game.game_over:
                    continue
                if event.key == pygame.K_LEFT:
                    game.move(-1)
                elif event.key == pygame.K_RIGHT:
                    game.move(1)
                elif event.key == pygame.K_UP:
                    game.rotate()
                elif event.key == pygame.K_DOWN:
                    game.soft_drop()
                elif event.key == pygame.K_SPACE:
                    game.hard_drop()

        screen.fill(BLACK)
        draw_board(screen, game)
        draw_piece(screen, game.current)
        draw_grid(screen)
        draw_next_piece(screen, game.next_piece, font)
        draw_text_info(screen, game, font)

        if game.game_over:
            draw_game_over(screen, font)

        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
