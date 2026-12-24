import asyncio
import random
import pygame

# Initialize pygame
pygame.init()
pygame.font.init()

# Constants
WIDTH, HEIGHT = 600, 700
GRID_SIZE = 3
CELL_SIZE = 140
GRID_OFFSET_X = (WIDTH - (GRID_SIZE * CELL_SIZE)) // 2
GRID_OFFSET_Y = 150

# Colors (Neon Palette)
BG_COLOR = (10, 10, 20)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 128)
YELLOW = (255, 255, 0)
WHITE = (255, 255, 255)
GRAY = (50, 50, 80)
DARK_GRAY = (30, 30, 50)

# Setup screen
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Neon Tic Tac Toe")
clock = pygame.time.Clock()

# Fonts
FONT_SM = pygame.font.SysFont("arial", 20)
FONT_MD = pygame.font.SysFont("arial", 28)
FONT_LG = pygame.font.SysFont("arial", 48, bold=True)

class NeonTicTacToe:
    def __init__(self):
        self.reset_game()
        self.score_x = 0
        self.score_o = 0

    def reset_game(self):
        self.board = [["" for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        self.current_player = "X"  # X always goes first
        self.game_over = False
        self.winner = None
        self.win_line = []
        self.timer = 15.0
        self.status_text = "Player X's Turn"

    def handle_click(self, pos):
        if self.game_over:
            return

        # Check restart button click
        restart_btn = pygame.Rect(WIDTH - 130, 20, 110, 40)
        if restart_btn.collidepoint(pos):
            self.reset_game()
            return

        # Player turn check (Only allow click if it's Player X's turn)
        if self.current_player != "X":
            return

        # Check grid clicks
        x, y = pos
        if GRID_OFFSET_X <= x <= GRID_OFFSET_X + GRID_SIZE * CELL_SIZE and \
           GRID_OFFSET_Y <= y <= GRID_OFFSET_Y + GRID_SIZE * CELL_SIZE:
            row = (y - GRID_OFFSET_Y) // CELL_SIZE
            col = (x - GRID_OFFSET_X) // CELL_SIZE

            if self.board[row][col] == "":
                self.make_move(row, col, "X")

    def make_move(self, row, col, player):
        self.board[row][col] = player
        
        # Check win/draw
        if self.check_win(player):
            self.game_over = True
            self.winner = player
            self.status_text = f"Player {player} Wins!"
            if player == "X":
                self.score_x += 1
            else:
                self.score_o += 1
        elif self.check_draw():
            self.game_over = True
            self.winner = None
            self.status_text = "It's a Draw!"
        else:
            # Switch turn
            self.current_player = "O" if player == "X" else "X"
            self.status_text = f"Player X's Turn" if self.current_player == "X" else "AI O's Turn"
            self.timer = 15.0

    def ai_move(self):
        if self.game_over or self.current_player != "O":
            return

        # AI (Easy): Random empty cells
        empty_cells = []
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                if self.board[r][c] == "":
                    empty_cells.append((r, c))

        if empty_cells:
            r, c = random.choice(empty_cells)
            self.make_move(r, c, "O")

    def check_win(self, player):
        # Rows
        for r in range(GRID_SIZE):
            if all(self.board[r][c] == player for c in range(GRID_SIZE)):
                self.win_line = [((r, 0), (r, 2))]
                return True
        # Cols
        for c in range(GRID_SIZE):
            if all(self.board[r][c] == player for r in range(GRID_SIZE)):
                self.win_line = [((0, c), (2, c))]
                return True
        # Diagonals
        if all(self.board[i][i] == player for i in range(GRID_SIZE)):
            self.win_line = [((0, 0), (2, 2))]
            return True
        if all(self.board[i][GRID_SIZE - 1 - i] == player for i in range(GRID_SIZE)):
            self.win_line = [((0, 2), (2, 0))]
            return True
        return False

    def check_draw(self):
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                if self.board[r][c] == "":
                    return False
        return True

    def update(self, dt):
        if not self.game_over:
            self.timer -= dt
            if self.timer <= 0:
                self.game_over = True
                self.winner = "O" if self.current_player == "X" else "X"
                self.status_text = f"Time out! Player {self.winner} wins!"
                if self.winner == "X":
                    self.score_x += 1
                else:
                    self.score_o += 1

            # Trigger AI move after a small pause if it's AI turn
            if self.current_player == "O" and not self.game_over:
                # Add a tiny artificial delay loop or just call it directly for simplicity
                self.ai_move()

    def draw(self, surface):
        surface.fill(BG_COLOR)

        # Draw Title
        title_surf = FONT_LG.render("NEON TIC TAC TOE", True, CYAN)
        surface.blit(title_surf, (WIDTH // 2 - title_surf.get_width() // 2, 20))

        # Restart Button
        restart_btn = pygame.Rect(WIDTH - 130, 20, 110, 40)
        pygame.draw.rect(surface, DARK_GRAY, restart_btn, border_radius=8)
        pygame.draw.rect(surface, MAGENTA, restart_btn, 2, border_radius=8)
        btn_text = FONT_SM.render("RESTART", True, WHITE)
        surface.blit(btn_text, (restart_btn.centerx - btn_text.get_width() // 2, restart_btn.centery - btn_text.get_height() // 2))

        # Scores & Status
        score_text = FONT_MD.render(f"X: {score_format(self.score_x)}  |  O: {score_format(self.score_o)}", True, WHITE)
        surface.blit(score_text, (20, 25))

        status_surf = FONT_MD.render(self.status_text, True, YELLOW if not self.game_over else MAGENTA)
        surface.blit(status_surf, (WIDTH // 2 - status_surf.get_width() // 2, 90))

        # Timer Bar
        timer_width = int((max(0.0, self.timer) / 15.0) * (GRID_SIZE * CELL_SIZE))
        timer_rect = pygame.Rect(GRID_OFFSET_X, GRID_OFFSET_Y - 15, GRID_SIZE * CELL_SIZE, 6)
        fill_rect = pygame.Rect(GRID_OFFSET_X, GRID_OFFSET_Y - 15, timer_width, 6)
        pygame.draw.rect(surface, GRAY, timer_rect, border_radius=3)
        pygame.draw.rect(surface, CYAN if self.current_player == "X" else MAGENTA, fill_rect, border_radius=3)

        # Draw Grid
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                rect = pygame.Rect(GRID_OFFSET_X + c * CELL_SIZE, GRID_OFFSET_Y + r * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                pygame.draw.rect(surface, DARK_GRAY, rect)
                pygame.draw.rect(surface, CYAN, rect, 2)

                # Draw Marks
                mark = self.board[r][c]
                if mark == "X":
                    # Draw Neon X
                    offset = 35
                    pygame.draw.line(surface, CYAN, (rect.left + offset, rect.top + offset), (rect.right - offset, rect.bottom - offset), 6)
                    pygame.draw.line(surface, CYAN, (rect.right - offset, rect.top + offset), (rect.left + offset, rect.bottom - offset), 6)
                elif mark == "O":
                    # Draw Neon O
                    pygame.draw.circle(surface, MAGENTA, rect.center, 40, 6)

        # Draw Winning Line
        if self.win_line:
            for start, end in self.win_line:
                start_pos = (GRID_OFFSET_X + start[1] * CELL_SIZE + CELL_SIZE // 2, GRID_OFFSET_Y + start[0] * CELL_SIZE + CELL_SIZE // 2)
                end_pos = (GRID_OFFSET_X + end[1] * CELL_SIZE + CELL_SIZE // 2, GRID_OFFSET_Y + end[0] * CELL_SIZE + CELL_SIZE // 2)
                pygame.draw.line(surface, YELLOW, start_pos, end_pos, 8)

        # Footer control hint
        hint_surf = FONT_SM.render("Press SPACEBAR to Restart", True, GRAY)
        surface.blit(hint_surf, (WIDTH // 2 - hint_surf.get_width() // 2, HEIGHT - 35))


def score_format(val):
    return str(val)


async def main():
    game = NeonTicTacToe()
    
    running = True
    while running:
        dt = clock.tick(60) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    game.handle_click(event.pos)
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    game.reset_game()

        game.update(dt)
        game.draw(screen)
        pygame.display.flip()

        await asyncio.sleep(0)

    pygame.quit()

if __name__ == "__main__":
    asyncio.run(main())