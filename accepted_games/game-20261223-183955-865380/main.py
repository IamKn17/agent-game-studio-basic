import asyncio
import sys
import pygame

# Initialize Pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 800, 700
FPS = 60

# Colors (Minecraft Palette)
BG_COLOR = (43, 43, 43)
DIRT_COLOR = (118, 83, 53)
SLOT_BG = (80, 60, 40)
SLOT_BORDER = (40, 30, 20)
GRASS_TOP = (95, 159, 53)
GRASS_SIDE = (118, 83, 53)
COBBLE_BASE = (115, 115, 115)
COBBLE_DARK = (70, 70, 70)
COBBLE_LIGHT = (145, 145, 145)
TEXT_COLOR = (255, 255, 255)
UI_BG = (30, 30, 30, 200)

# Set up display
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Block Tac Toe")
clock = pygame.time.Clock()

# Fonts
font_large = pygame.font.SysFont("Arial", 48, bold=True)
font_medium = pygame.font.SysFont("Arial", 28, bold=True)
font_small = pygame.font.SysFont("Arial", 20, bold=True)

def draw_grass_block(surf, rect):
    # Draw a stylized Grass Block icon
    pygame.draw.rect(surf, DIRT_COLOR, rect)
    # Grass top
    top_rect = pygame.Rect(rect.x, rect.y, rect.width, rect.height // 3)
    pygame.draw.rect(surf, GRASS_TOP, top_rect)
    # Pixel details / texture
    pygame.draw.rect(surf, (75, 130, 40), (rect.x + rect.width//4, rect.y + 2, 8, 4))
    pygame.draw.rect(surf, (135, 95, 60), (rect.x + rect.width//2, rect.y + rect.height//2, 10, 10))
    pygame.draw.rect(surf, (90, 65, 40), (rect.x + 6, rect.y + rect.height - 12, 8, 8))
    # Border
    pygame.draw.rect(surf, (20, 20, 20), rect, 3)

def draw_cobble_block(surf, rect):
    # Draw a stylized Cobblestone Block icon
    pygame.draw.rect(surf, COBBLE_BASE, rect)
    # Cobble stones pattern
    color1 = COBBLE_DARK
    color2 = COBBLE_LIGHT
    w, h = rect.width, rect.height
    x, y = rect.x, rect.y
    
    pygame.draw.rect(surf, color1, (x + 2, y + 2, w//2 - 3, h//2 - 3))
    pygame.draw.rect(surf, color2, (x + w//2, y + 2, w//2 - 2, h//2 - 3))
    pygame.draw.rect(surf, color2, (x + 2, y + h//2, w//2 - 3, h//2 - 2))
    pygame.draw.rect(surf, color1, (x + w//2, y + h//2, w//2 - 2, h//2 - 2))
    
    # Border
    pygame.draw.rect(surf, (30, 30, 30), rect, 3)

class Game:
    def __init__(self):
        self.grid_size = 3
        self.board = [[None for _ in range(3)] for _ in range(3)]
        self.turn = 1  # 1 for Grass, 2 for Cobble
        self.scores = {1: 0, 2: 0}
        self.winner = None  # 1, 2, or 'Draw', or None
        self.winning_line = None
        self.menu_active = False

        # Grid layout geometry
        self.cell_size = 120
        self.grid_width = self.cell_size * 3
        self.grid_left = (WIDTH - self.grid_width) // 2
        self.grid_top = 180

    def reset_board(self):
        self.board = [[None for _ in range(3)] for _ in range(3)]
        self.turn = 1
        self.winner = None
        self.winning_line = None

    def check_win(self):
        b = self.board
        # Rows
        for r in range(3):
            if b[r][0] == b[r][1] == b[r][2] and b[r][0] is not None:
                self.winning_line = [(r, 0), (r, 1), (r, 2)]
                return b[r][0]
        # Cols
        for c in range(3):
            if b[0][c] == b[1][c] == b[2][c] and b[0][c] is not None:
                self.winning_line = [(0, c), (1, c), (2, c)]
                return b[0][c]
        # Diagonals
        if b[0][0] == b[1][1] == b[2][2] and b[0][0] is not None:
            self.winning_line = [(0, 0), (1, 1), (2, 2)]
            return b[0][0]
        if b[0][2] == b[1][1] == b[2][0] and b[0][2] is not None:
            self.winning_line = [(0, 2), (1, 1), (2, 0)]
            return b[0][2]

        # Check draw
        if all(b[r][c] is not None for r in range(3) for c in range(3)):
            return 'Draw'

        return None

    def handle_click(self, pos):
        if self.menu_active:
            return

        if self.winner is not None:
            # Check if respawn button clicked
            btn_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2 + 60, 200, 50)
            if btn_rect.collidepoint(pos):
                self.reset_board()
            return

        # Check grid clicks
        x, y = pos
        if self.grid_left <= x < self.grid_left + self.grid_width and \
           self.grid_top <= y < self.grid_top + self.grid_width:
            col = (x - self.grid_left) // self.cell_size
            row = (y - self.grid_top) // self.cell_size

            if self.board[row][col] is None:
                self.board[row][col] = self.turn
                res = self.check_win()
                if res is not None:
                    self.winner = res
                    if res in (1, 2):
                        self.scores[res] += 1
                else:
                    self.turn = 2 if self.turn == 1 else 1

    def update(self):
        pass

    def draw(self):
        screen.fill(BG_COLOR)

        # Title
        title_surf = font_large.render("BLOCK TAC TOE", True, TEXT_COLOR)
        screen.blit(title_surf, (WIDTH // 2 - title_surf.get_width() // 2, 20))

        # Score board
        s1_text = font_small.render(f"Player 1 (Grass): {self.scores[1]}", True, GRASS_TOP)
        s2_text = font_small.render(f"Player 2 (Cobble): {self.scores[2]}", True, COBBLE_LIGHT)
        screen.blit(s1_text, (80, 90))
        screen.blit(s2_text, (WIDTH - s2_text.get_width() - 80, 90))

        # Turn indicator
        if self.winner is None:
            turn_label = "Player 1's Turn (Grass)" if self.turn == 1 else "Player 2's Turn (Cobble)"
            turn_color = GRASS_TOP if self.turn == 1 else COBBLE_LIGHT
            turn_surf = font_medium.render(turn_label, True, turn_color)
            screen.blit(turn_surf, (WIDTH // 2 - turn_surf.get_width() // 2, 125))

        # Draw 3x3 Grid (Crafting table style)
        pygame.draw.rect(screen, (70, 50, 30), (self.grid_left - 8, self.grid_top - 8, self.grid_width + 16, self.grid_width + 16))
        
        for r in range(3):
            for c in range(3):
                cell_x = self.grid_left + c * self.cell_size
                cell_y = self.grid_top + r * self.cell_size
                
                # Slot background
                slot_rect = pygame.Rect(cell_x + 4, cell_y + 4, self.cell_size - 8, self.cell_size - 8)
                pygame.draw.rect(screen, SLOT_BG, slot_rect)
                pygame.draw.rect(screen, SLOT_BORDER, slot_rect, 4)

                # Draw pieces
                val = self.board[r][c]
                if val == 1:
                    draw_grass_block(screen, pygame.Rect(cell_x + 16, cell_y + 16, self.cell_size - 32, self.cell_size - 32))
                elif val == 2:
                    draw_cobble_block(screen, pygame.Rect(cell_x + 16, cell_y + 16, self.cell_size - 32, self.cell_size - 32))

        # Highlight winning line
        if self.winning_line:
            for (r, c) in self.winning_line:
                cell_x = self.grid_left + c * self.cell_size
                cell_y = self.grid_top + r * self.cell_size
                highlight_rect = pygame.Rect(cell_x + 4, cell_y + 4, self.cell_size - 8, self.cell_size - 8)
                pygame.draw.rect(screen, (255, 255, 0), highlight_rect, 4)

        # Victory / Draw Banner overlay
        if self.winner is not None:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            screen.blit(overlay, (0, 0))

            # Banner box
            banner_rect = pygame.Rect(WIDTH // 2 - 220, HEIGHT // 2 - 110, 440, 240)
            pygame.draw.rect(screen, (50, 40, 30), banner_rect)
            pygame.draw.rect(screen, (150, 120, 90), banner_rect, 6)

            if self.winner == 'Draw':
                msg = "It's a Draw!"
                msg_color = TEXT_COLOR
            elif self.winner == 1:
                msg = "Player 1 Wins!"
                msg_color = GRASS_TOP
            else:
                msg = "Player 2 Wins!"
                msg_color = COBBLE_LIGHT

            msg_surf = font_large.render(msg, True, msg_color)
            screen.blit(msg_surf, (WIDTH // 2 - msg_surf.get_width() // 2, HEIGHT // 2 - 80))

            # Respawn Button
            btn_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT // 2 + 10, 200, 50)
            pygame.draw.rect(screen, (90, 140, 60), btn_rect)
            pygame.draw.rect(screen, (40, 70, 30), btn_rect, 3)
            btn_surf = font_medium.render("Respawn", True, TEXT_COLOR)
            screen.blit(btn_surf, (WIDTH // 2 - btn_surf.get_width() // 2, HEIGHT // 2 + 19))

        # Controls footer
        footer_text = font_small.render("Controls: Left-Click to Place | R: Restart | Esc: Menu", True, (170, 170, 170))
        screen.blit(footer_text, (WIDTH // 2 - footer_text.get_width() // 2, HEIGHT - 40))

        # Menu Overlay
        if self.menu_active:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 200))
            screen.blit(overlay, (0, 0))

            menu_box = pygame.Rect(WIDTH // 2 - 250, HEIGHT // 2 - 150, 500, 300)
            pygame.draw.rect(screen, (60, 50, 40), menu_box)
            pygame.draw.rect(screen, (180, 150, 110), menu_box, 6)

            m_title = font_large.render("Game Menu", True, TEXT_COLOR)
            screen.blit(m_title, (WIDTH // 2 - m_title.get_width() // 2, HEIGHT // 2 - 120))

            resume_rect = pygame.Rect(WIDTH // 2 - 150, HEIGHT // 2 - 40, 300, 45)
            pygame.draw.rect(screen, (100, 80, 60), resume_rect)
            pygame.draw.rect(screen, (140, 120, 100), resume_rect, 3)
            r_surf = font_medium.render("Resume Game", True, TEXT_COLOR)
            screen.blit(r_surf, (WIDTH // 2 - r_surf.get_width() // 2, HEIGHT // 2 - 33))

            restart_rect = pygame.Rect(WIDTH // 2 - 150, HEIGHT // 2 + 20, 300, 45)
            pygame.draw.rect(screen, (140, 60, 60), restart_rect)
            pygame.draw.rect(screen, (180, 90, 90), restart_rect, 3)
            rs_surf = font_medium.render("Restart Match", True, TEXT_COLOR)
            screen.blit(rs_surf, (WIDTH // 2 - rs_surf.get_width() // 2, HEIGHT // 2 + 27))

async def main():
    game = Game()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    game.menu_active = not game.menu_active
                elif event.key == pygame.K_r:
                    game.reset_board()
                    game.menu_active = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if game.menu_active:
                    # Check menu clicks
                    resume_rect = pygame.Rect(WIDTH // 2 - 150, HEIGHT // 2 - 40, 300, 45)
                    restart_rect = pygame.Rect(WIDTH // 2 - 150, HEIGHT // 2 + 20, 300, 45)
                    if resume_rect.collidepoint(event.pos):
                        game.menu_active = False
                    elif restart_rect.collidepoint(event.pos):
                        game.reset_board()
                        game.menu_active = False
                else:
                    game.handle_click(event.pos)

        game.update()
        game.draw()
        pygame.display.flip()
        clock.tick(FPS)
        await asyncio.sleep(0)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    asyncio.run(main())