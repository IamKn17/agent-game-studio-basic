import asyncio
import random
import pygame

# Initialize Pygame
pygame.init()
pygame.font.init()

# Constants
WIDTH, HEIGHT = 640, 480
FPS = 60

# Colors (Neon Theme)
BG_COLOR = (10, 10, 20)
GRID_COLOR = (0, 255, 255)       # Cyan
X_COLOR = (0, 255, 255)          # Cyan
O_COLOR = (255, 0, 127)          # Neon Magenta
TEXT_COLOR = (255, 255, 255)
TIMER_COLOR = (255, 255, 0)      # Yellow
BUTTON_BG = (30, 30, 60)
BUTTON_HOVER = (60, 60, 120)
BUTTON_BORDER = (0, 255, 255)

class NeonTicTacToe:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Neon Tic Tac Toe")
        self.clock = pygame.time.Clock()
        
        # Fonts
        self.font_small = pygame.font.SysFont("Arial", 20)
        self.font_medium = pygame.font.SysFont("Arial", 24, bold=True)
        self.font_large = pygame.font.SysFont("Arial", 36, bold=True)
        
        # Game State
        self.board = [["" for _ in range(3)] for _ in range(3)]
        self.turn = "X"  # X is player, O is AI
        self.game_over = False
        self.winner = None  # "X", "O", or "Tie"
        
        # Scores
        self.scores = {"X": 0, "O": 0, "Tie": 0}
        
        # Timer (15 seconds per turn)
        self.turn_time_left = 15.0
        self.last_tick = pygame.time.get_ticks()
        
        # Grid dimensions & positioning
        self.grid_size = 300
        self.cell_size = self.grid_size // 3
        self.grid_x = (WIDTH - self.grid_size) // 2
        self.grid_y = 130
        
        # Restart button rect
        self.restart_rect = pygame.Rect(WIDTH // 2 - 70, 435, 140, 35)

    def reset_game(self):
        self.board = [["" for _ in range(3)] for _ in range(3)]
        self.turn = "X"
        self.game_over = False
        self.winner = None
        self.turn_time_left = 15.0
        self.last_tick = pygame.time.get_ticks()

    def check_win(self, board, player):
        # Check rows, cols, diagonals
        for r in range(3):
            if all(board[r][c] == player for c in range(3)):
                return True
        for c in range(3):
            if all(board[r][c] == player for r in range(3)):
                return True
        if all(board[i][i] == player for i in range(3)):
            return True
        if all(board[i][2 - i] == player for i in range(3)):
            return True
        return False

    def check_draw(self, board):
        return all(board[r][c] != "" for r in range(3) for c in range(3))

    def make_move(self, row, col, player):
        if self.board[row][col] == "" and not self.game_over:
            self.board[row][col] = player
            
            if self.check_win(self.board, player):
                self.game_over = True
                self.winner = player
                self.scores[player] += 1
            elif self.check_draw(self.board):
                self.game_over = True
                self.winner = "Tie"
                self.scores["Tie"] += 1
            else:
                # Switch turn
                self.turn = "O" if player == "X" else "X"
                self.turn_time_left = 15.0
                self.last_tick = pygame.time.get_ticks()
            return True
        return False

    def ai_move(self):
        if self.game_over or self.turn != "O":
            return

        # Easy AI: tries to win or block if immediate, otherwise random
        empty_cells = [(r, c) for r in range(3) for c in range(3) if self.board[r][c] == ""]
        if not empty_cells:
            return

        chosen_cell = None

        # 1. Check if AI can win in one move
        for r, c in empty_cells:
            self.board[r][c] = "O"
            if self.check_win(self.board, "O"):
                chosen_cell = (r, c)
                self.board[r][c] = ""
                break
            self.board[r][c] = ""

        # 2. Check if Player can win in one move, and block them (suboptimal: 50% chance to block)
        if not chosen_cell:
            for r, c in empty_cells:
                self.board[r][c] = "X"
                if self.check_win(self.board, "X") and random.random() < 0.7:
                    chosen_cell = (r, c)
                    self.board[r][c] = ""
                    break
                self.board[r][c] = ""

        # 3. Otherwise pick random
        if not chosen_cell:
            chosen_cell = random.choice(empty_cells)

        self.make_move(chosen_cell[0], chosen_cell[1], "O")

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    self.reset_game()
                    
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_pos = event.pos
                
                # Check restart button
                if self.restart_rect.collidepoint(mouse_pos):
                    self.reset_game()
                    continue
                
                # Check grid clicks if it's player X's turn
                if not self.game_over and self.turn == "X":
                    if (self.grid_x <= mouse_pos[0] <= self.grid_x + self.grid_size and
                        self.grid_y <= mouse_pos[1] <= self.grid_y + self.grid_size):
                        
                        col = (mouse_pos[0] - self.grid_x) // self.cell_size
                        row = (mouse_pos[1] - self.grid_y) // self.cell_size
                        self.make_move(row, col, "X")
                        
        return True

    def update(self):
        if not self.game_over:
            current_time = pygame.time.get_ticks()
            elapsed = (current_time - self.last_tick) / 1000.0
            self.last_tick = current_time
            self.turn_time_left -= elapsed
            
            if self.turn_time_left <= 0:
                # Timer expired -> active player loses turn/game
                self.game_over = True
                self.winner = "O" if self.turn == "X" else "X"
                self.scores[self.winner] += 1
                self.turn_time_left = 0
            
            # If it's AI turn, trigger AI move after a slight delay or immediately
            if self.turn == "O" and not self.game_over:
                # Add a natural thinking delay for AI
                pygame.time.delay(300)
                self.ai_move()

    def draw_glow_line(self, start_pos, end_pos, color, width=3):
        # Simple neon glow simulation by drawing lines with decreasing opacity/thickness
        pygame.draw.line(self.screen, color, start_pos, end_pos, width)

    def draw(self):
        self.screen.fill(BG_COLOR)
        
        # Title
        title_surf = self.font_large.render("NEON TIC TAC TOE", True, GRID_COLOR)
        self.screen.blit(title_surf, (WIDTH // 2 - title_surf.get_width() // 2, 10))
        
        # Scoreboard
        score_text = f"Player (X): {self.scores['X']}   |   AI (O): {self.scores['O']}   |   Ties: {self.scores['Tie']}"
        score_surf = self.font_small.render(score_text, True, TEXT_COLOR)
        self.screen.blit(score_surf, (WIDTH // 2 - score_surf.get_width() // 2, 50))
        
        # Turn Indicator & Timer
        if not self.game_over:
            turn_str = "Your Turn (X)" if self.turn == "X" else "AI Thinking (O)..."
            turn_surf = self.font_medium.render(turn_str, True, X_COLOR if self.turn == "X" else O_COLOR)
            
            timer_surf = self.font_medium.render(f"Timer: {max(0, int(self.turn_time_left))}s", True, TIMER_COLOR)
            
            self.screen.blit(turn_surf, (self.grid_x, 85))
            self.screen.blit(timer_surf, (self.grid_x + self.grid_size - timer_surf.get_width(), 85))
        else:
            if self.winner == "Tie":
                end_str = "It's a Tie! Press Space or Restart."
                end_color = TEXT_COLOR
            elif self.winner == "X":
                end_str = "You Win! Press Space or Restart."
                end_color = X_COLOR
            else:
                end_str = "AI Wins! Press Space or Restart."
                end_color = O_COLOR
            end_surf = self.font_medium.render(end_str, True, end_color)
            self.screen.blit(end_surf, (WIDTH // 2 - end_surf.get_width() // 2, 85))

        # Draw Grid Lines (Neon Style)
        # Vertical lines
        pygame.draw.line(self.screen, GRID_COLOR, (self.grid_x + self.cell_size, self.grid_y), (self.grid_x + self.cell_size, self.grid_y + self.grid_size), 3)
        pygame.draw.line(self.screen, GRID_COLOR, (self.grid_x + self.cell_size * 2, self.grid_y), (self.grid_x + self.cell_size * 2, self.grid_y + self.grid_size), 3)
        # Horizontal lines
        pygame.draw.line(self.screen, GRID_COLOR, (self.grid_x, self.grid_y + self.cell_size), (self.grid_x + self.grid_size, self.grid_y + self.cell_size), 3)
        pygame.draw.line(self.screen, GRID_COLOR, (self.grid_x, self.grid_y + self.cell_size * 2), (self.grid_x + self.grid_size, self.grid_y + self.cell_size * 2), 3)

        # Draw Marks (X and O)
        for r in range(3):
            for c in range(3):
                cell_left = self.grid_x + c * self.cell_size
                cell_top = self.grid_y + r * self.cell_size
                mark = self.board[r][c]
                
                pad = 20
                if mark == "X":
                    # Draw Cyan X
                    start1 = (cell_left + pad, cell_top + pad)
                    end1 = (cell_left + self.cell_size - pad, cell_top + self.cell_size - pad)
                    start2 = (cell_left + self.cell_size - pad, cell_top + pad)
                    end2 = (cell_left + pad, cell_top + self.cell_size - pad)
                    pygame.draw.line(self.screen, X_COLOR, start1, end1, 5)
                    pygame.draw.line(self.screen, X_COLOR, start2, end2, 5)
                elif mark == "O":
                    # Draw Magenta O
                    center = (cell_left + self.cell_size // 2, cell_top + self.cell_size // 2)
                    radius = self.cell_size // 2 - pad
                    pygame.draw.circle(self.screen, O_COLOR, center, radius, 5)

        # Draw Restart Button
        mouse_pos = pygame.mouse.get_pos()
        btn_color = BUTTON_HOVER if self.restart_rect.collidepoint(mouse_pos) else BUTTON_BG
        pygame.draw.rect(self.screen, btn_color, self.restart_rect, border_radius=6)
        pygame.draw.rect(self.screen, BUTTON_BORDER, self.restart_rect, 2, border_radius=6)
        
        btn_text = self.font_small.render("RESTART", True, TEXT_COLOR)
        self.screen.blit(btn_text, (self.restart_rect.centerx - btn_text.get_width() // 2, 
                                    self.restart_rect.centery - btn_text.get_height() // 2))

        pygame.display.flip()

async def main():
    game = NeonTicTacToe()
    running = True
    while running:
        running = game.handle_events()
        game.update()
        game.draw()
        game.clock.tick(FPS)
        await asyncio.sleep(0)

if __name__ == "__main__":
    asyncio.run(main())