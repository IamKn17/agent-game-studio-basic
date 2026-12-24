import asyncio
import sys
import pygame

# Initialize Pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 800, 700
FPS = 60

# Colors (Minecraft Palette)
BG_COLOR = (144, 202, 249)      # Sky blue
UI_BG = (50, 50, 50)          # Dark grey for panels
TEXT_COLOR = (255, 255, 255)
DIRT_COLOR = (121, 85, 58)    # Brown
DIRT_TOP = (139, 115, 85)     # Lighter brown for top surface
STONE_COLOR = (128, 128, 128) # Grey
STONE_TOP = (169, 169, 169)   # Lighter grey
GRID_BG = (180, 180, 180)     # Light grey grid base
LINE_COLOR = (80, 80, 80)     # Grid line color
BUTTON_COLOR = (92, 148, 252)
BUTTON_HOVER = (120, 170, 255)

# Setup Screen
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Blocky Tic Tac Toe")
clock = pygame.time.Clock()

# Fonts
font_large = pygame.font.SysFont("Courier New", 32, bold=True)
font_med = pygame.font.SysFont("Courier New", 22, bold=True)
font_small = pygame.font.SysFont("Courier New", 18, bold=True)

class Game:
    def __init__(self):
        self.reset()
        self.scores = {1: 0, 2: 0}

    def reset(self):
        # 3x3 grid: 0 = empty, 1 = Dirt (Player 1), 2 = Stone (Player 2)
        self.grid = [[0 for _ in range(3)] for _ in range(3)]
        self.current_player = 1  # Player 1 starts
        self.winner = None       # None, 1, 2, or 'Draw'
        self.winning_line = []   # Coordinates of winning cells

    def handle_click(self, pos):
        if self.winner is not None:
            return

        # Check grid clicks
        # Grid area: centered 3x3 of 120x120 cells = 360x360 total
        start_x = (WIDTH - 360) // 2
        start_y = 180
        
        for r in range(3):
            for c in range(3):
                cell_rect = pygame.Rect(start_x + c * 125, start_y + r * 125, 120, 120)
                if cell_rect.collidepoint(pos):
                    if self.grid[r][c] == 0:
                        self.grid[r][c] = self.current_player
                        if self.check_win(self.current_player):
                            self.winner = self.current_player
                            self.scores[self.current_player] += 1
                        elif self.check_draw():
                            self.winner = 'Draw'
                        else:
                            self.current_player = 2 if self.current_player == 1 else 1

        # Check Respawn button click
        btn_rect = pygame.Rect(WIDTH // 2 - 100, 580, 200, 50)
        if btn_rect.collidepoint(pos):
            self.reset()

    def check_win(self, player):
        g = self.grid
        # Rows
        for r in range(3):
            if g[r][0] == player and g[r][1] == player and g[r][2] == player:
                self.winning_line = [(r, 0), (r, 1), (r, 2)]
                return True
        # Columns
        for c in range(3):
            if g[0][c] == player and g[1][c] == player and g[2][c] == player:
                self.winning_line = [(0, c), (1, c), (2, c)]
                return True
        # Diagonals
        if g[0][0] == player and g[1][1] == player and g[2][2] == player:
            self.winning_line = [(0, 0), (1, 1), (2, 2)]
            return True
        if g[0][2] == player and g[1][1] == player and g[2][0] == player:
            self.winning_line = [(0, 2), (1, 1), (2, 0)]
            return True
        return False

    def check_draw(self):
        for r in range(3):
            for c in range(3):
                if self.grid[r][c] == 0:
                    return False
        return True

    def draw_voxel_block(self, surface, rect, block_type):
        x, y, w, h = rect.x, rect.y, rect.width, rect.height
        
        if block_type == 1: # Dirt Block
            base_col = DIRT_COLOR
            top_col = DIRT_TOP
            edge_col = (90, 60, 40)
        else: # Stone Block
            base_col = STONE_COLOR
            top_col = STONE_TOP
            edge_col = (90, 90, 90)

        # Draw main box base
        pygame.draw.rect(surface, base_col, rect)
        
        # 3D Minecraft isometric block flair (top face & borders)
        top_face = pygame.Rect(x, y, w, h // 3)
        pygame.draw.rect(surface, top_col, top_face)
        
        # Inner pixel details / texture simulation
        if block_type == 1:
            # Dirt specks
            pygame.draw.rect(surface, edge_col, (x + 15, y + 45, 15, 15))
            pygame.draw.rect(surface, edge_col, (x + 75, y + 80, 20, 15))
            pygame.draw.rect(surface, edge_col, (x + 45, y + 70, 15, 20))
        else:
            # Stone cracks/specks
            pygame.draw.rect(surface, edge_col, (x + 20, y + 50, 25, 10))
            pygame.draw.rect(surface, edge_col, (x + 70, y + 75, 15, 25))
            pygame.draw.rect(surface, edge_col, (x + 50, y + 40, 10, 10))

        # Outer dark border for voxel look
        pygame.draw.rect(surface, (30, 30, 30), rect, 4)

    def draw(self, surface):
        surface.fill(BG_COLOR)

        # 1. Top Status Bar
        status_bg = pygame.Rect(0, 0, WIDTH, 100)
        pygame.draw.rect(surface, UI_BG, status_bg)
        pygame.draw.line(surface, (30, 30, 30), (0, 100), (WIDTH, 100), 4)

        # Status text
        if self.winner is None:
            turn_name = "Player 1 (Dirt)" if self.current_player == 1 else "Player 2 (Stone)"
            turn_text = font_med.render(f"Turn: {turn_name}", True, TEXT_COLOR)
        elif self.winner == 'Draw':
            turn_text = font_large.render("It's a Draw! Press R or Respawn", True, (255, 215, 0))
        else:
            winner_name = "Player 1 (Dirt)" if self.winner == 1 else "Player 2 (Stone)"
            turn_text = font_large.render(f"{winner_name} Wins! Press R or Respawn", True, (0, 255, 0))
        
        surface.blit(turn_text, (WIDTH // 2 - turn_text.get_width() // 2, 20))

        # Scores
        score_text = font_small.render(f"Scores -> P1 (Dirt): {self.scores[1]}  |  P2 (Stone): {self.scores[2]}", True, (200, 200, 200))
        surface.blit(score_text, (WIDTH // 2 - score_text.get_width() // 2, 62))

        # 2. 3x3 Grid Rendering
        start_x = (WIDTH - 360) // 2
        start_y = 180

        for r in range(3):
            for c in range(3):
                cell_rect = pygame.Rect(start_x + c * 125, start_y + r * 125, 120, 120)
                
                # Highlight winning cells
                is_winning_cell = (r, c) in self.winning_line
                if is_winning_cell:
                    pygame.draw.rect(surface, (255, 255, 0), cell_rect.inflate(8, 8))

                # Cell background
                pygame.draw.rect(surface, GRID_BG, cell_rect)
                pygame.draw.rect(surface, LINE_COLOR, cell_rect, 4)

                # Draw block if placed
                val = self.grid[r][c]
                if val != 0:
                    self.draw_voxel_block(surface, cell_rect, val)

        # 3. Respawn Button
        mouse_pos = pygame.mouse.get_pos()
        btn_rect = pygame.Rect(WIDTH // 2 - 100, 580, 200, 50)
        is_hovered = btn_rect.collidepoint(mouse_pos)
        
        pygame.draw.rect(surface, BUTTON_HOVER if is_hovered else BUTTON_COLOR, btn_rect, border_radius=6)
        pygame.draw.rect(surface, (30, 30, 30), btn_rect, 3, border_radius=6)
        
        btn_text = font_med.render("RESPAWN (R)", True, TEXT_COLOR)
        surface.blit(btn_text, (btn_rect.centerx - btn_text.get_width() // 2, btn_rect.centery - btn_text.get_height() // 2))

        # Controls instructions at the very bottom
        controls_text = font_small.render("Controls: Left Click to Place Block | R Key or Button to Respawn", True, (60, 60, 60))
        surface.blit(controls_text, (WIDTH // 2 - controls_text.get_width() // 2, 650))


async def main():
    game = Game()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    game.handle_click(event.pos)
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    game.reset()

        game.draw(screen)
        pygame.display.flip()
        clock.tick(FPS)
        await asyncio.sleep(0)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    asyncio.run(main())