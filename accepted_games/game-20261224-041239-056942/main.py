import asyncio
import sys
import pygame

# Initialize Pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 600, 700
FPS = 60

# Colors
BG_COLOR = (43, 43, 43)
PANEL_COLOR = (60, 63, 65)
TEXT_COLOR = (240, 240, 240)
GRID_BG = (100, 70, 40)
GRID_BORDER = (50, 30, 10)
HOVER_COLOR = (255, 255, 255, 50)

# Setup Screen
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Blocky Tic Tac Toe: Minecraft Edition")
clock = pygame.time.Clock()

# Procedural Asset Generation for Minecraft-style blocks
def create_dirt_surface(size):
    surf = pygame.Surface((size, size))
    surf.fill((121, 85, 58)) # Base brown
    # Add pixel noise for dirt texture
    import random
    rng = random.Random(42)
    for _ in range(int(size * size * 0.15)):
        px = rng.randint(0, size - 1)
        py = rng.randint(0, size - 1)
        shade = rng.choice([(90, 60, 40), (140, 100, 70), (110, 75, 50)])
        surf.set_at((px, py), shade)
    # Add grass top line
    for x in range(size):
        surf.set_at((x, 0), (95, 153, 64))
        surf.set_at((x, 1), (110, 175, 75))
    return surf

def create_diamond_surface(size):
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    # Draw a stylized block
    block_rect = pygame.Rect(4, 4, size - 8, size - 8)
    pygame.draw.rect(surf, (0, 180, 180), block_rect)
    pygame.draw.rect(surf, (100, 240, 240), block_rect, 4)
    # Inner diamond facets
    center = size // 2
    points = [(center, 12), (size - 12, center), (center, size - 12), (12, center)]
    pygame.draw.polygon(surf, (220, 255, 255), points)
    pygame.draw.polygon(surf, (0, 120, 120), points, 2)
    return surf

def create_redstone_surface(size):
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    block_rect = pygame.Rect(4, 4, size - 8, size - 8)
    pygame.draw.rect(surf, (170, 0, 0), block_rect)
    pygame.draw.rect(surf, (255, 60, 60), block_rect, 4)
    # Inner redstone dust cross
    center = size // 2
    r_color = (255, 100, 100)
    pygame.draw.rect(surf, r_color, (center - 10, 16, 20, size - 32))
    pygame.draw.rect(surf, r_color, (16, center - 10, size - 32, 20))
    pygame.draw.rect(surf, (255, 200, 200), (center - 4, center - 4, 8, 8))
    return surf

# Generate Textures
CELL_SIZE = 130
dirt_tex = create_dirt_surface(CELL_SIZE)
diamond_tex = create_diamond_surface(CELL_SIZE - 20)
redstone_tex = create_redstone_surface(CELL_SIZE - 20)

# Game State
board = [[None, None, None], [None, None, None], [None, None, None]]
current_player = 1  # 1 for Diamond, 2 for Redstone
scores = {1: 0, 2: 0}
game_over = False
winner = None
winning_line = []

# Grid UI Rects
GRID_OFFSET_X = (WIDTH - (CELL_SIZE * 3 + 16)) // 2
GRID_OFFSET_Y = 180

def get_grid_rects():
    rects = []
    for row in range(3):
        for col in range(3):
            rx = GRID_OFFSET_X + col * (CELL_SIZE + 8)
            ry = GRID_OFFSET_Y + row * (CELL_SIZE + 8)
            rects.append((row, col, pygame.Rect(rx, ry, CELL_SIZE, CELL_SIZE)))
    return rects

def check_win():
    # Rows
    for r in range(3):
        if board[r][0] == board[r][1] == board[r][2] and board[r][0] is not None:
            return board[r][0], [(r, 0), (r, 1), (r, 2)]
    # Cols
    for c in range(3):
        if board[0][c] == board[1][c] == board[2][c] and board[0][c] is not None:
            return board[0][c], [(0, c), (1, c), (2, c)]
    # Diagonals
    if board[0][0] == board[1][1] == board[2][2] and board[0][0] is not None:
        return board[0][0], [(0, 0), (1, 1), (2, 2)]
    if board[0][2] == board[1][1] == board[2][0] and board[0][2] is not None:
        return board[0][2], [(0, 2), (1, 1), (2, 0)]
    
    # Check Draw
    if all(board[r][c] is not None for r in range(3) for c in range(3)):
        return "Draw", []

    return None, []

def reset_game():
    global board, current_player, game_over, winner, winning_line
    board = [[None, None, None], [None, None, None], [None, None, None]]
    current_player = 1
    game_over = False
    winner = None
    winning_line = []

async def main():
    global current_player, game_over, winner, winning_line
    
    font = pygame.font.SysFont("Arial", 24, bold=True)
    title_font = pygame.font.SysFont("Arial", 32, bold=True)
    
    # Respawn/Restart Button
    respawn_btn_rect = pygame.Rect(WIDTH // 2 - 100, 610, 200, 50)

    running = True
    while running:
        # Event Handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mouse_pos = event.pos
                
                # Check Respawn Button
                if respawn_btn_rect.collidepoint(mouse_pos):
                    reset_game()
                    continue
                
                # Check Grid clicks if game is active
                if not game_over:
                    for row, col, rect in get_grid_rects():
                        if rect.collidepoint(mouse_pos):
                            if board[row][col] is None:
                                board[row][col] = current_player
                                
                                # Check Win/Draw
                                res, line = check_win()
                                if res is not None:
                                    game_over = True
                                    winner = res
                                    winning_line = line
                                    if res in (1, 2):
                                        scores[res] += 1
                                else:
                                    # Switch turn
                                    current_player = 2 if current_player == 1 else 1

        # Drawing
        screen.fill(BG_COLOR)

        # Title
        title_surf = title_font.render("Blocky Tic Tac Toe: Minecraft Edition", True, TEXT_COLOR)
        screen.blit(title_surf, (WIDTH // 2 - title_surf.get_width() // 2, 20))

        # Turn / Status Indicator
        if not game_over:
            turn_text = "Current Turn: "
            turn_surf = font.render(turn_text, True, TEXT_COLOR)
            screen.blit(turn_surf, (WIDTH // 2 - 110, 75))
            if current_player == 1:
                screen.blit(diamond_tex, (WIDTH // 2 + 30, 65))
            else:
                screen.blit(redstone_tex, (WIDTH // 2 + 30, 65))
        else:
            if winner == "Draw":
                res_surf = title_font.render("It's a Draw!", True, (255, 200, 0))
            else:
                p_name = "Player 1 (Diamond)" if winner == 1 else "Player 2 (Redstone)"
                res_surf = title_font.render(f"{p_name} Wins!", True, (0, 255, 100))
            screen.blit(res_surf, (WIDTH // 2 - res_surf.get_width() // 2, 70))

        # Scoreboard
        score_str = f"Scores - Diamond: {scores[1]}  |  Redstone: {scores[2]}"
        score_surf = font.render(score_str, True, (200, 200, 200))
        screen.blit(score_surf, (WIDTH // 2 - score_surf.get_width() // 2, 125))

        # Draw Grid
        mouse_pos = pygame.mouse.get_pos()
        for row, col, rect in get_grid_rects():
            # Draw Dirt Block Background
            screen.blit(dirt_tex, rect.topleft)
            pygame.draw.rect(screen, GRID_BORDER, rect, 4)

            # Hover effect
            if not game_over and board[row][col] is None and rect.collidepoint(mouse_pos):
                hover_surf = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
                hover_surf.fill((255, 255, 255, 40))
                screen.blit(hover_surf, rect.topleft)

            # Draw Placed Blocks
            content = board[row][col]
            if content == 1:
                screen.blit(diamond_tex, (rect.x + 10, rect.y + 10))
            elif content == 2:
                screen.blit(redstone_tex, (rect.x + 10, rect.y + 10))

            # Highlight Winning Line
            if game_over and (row, col) in winning_line:
                hl_surf = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
                hl_surf.fill((255, 255, 0, 80))
                screen.blit(hl_surf, rect.topleft)

        # Draw Respawn / Restart Button
        btn_hovered = respawn_btn_rect.collidepoint(mouse_pos)
        btn_color = (90, 140, 90) if btn_hovered else (70, 110, 70)
        pygame.draw.rect(screen, btn_color, respawn_btn_rect, border_radius=8)
        pygame.draw.rect(screen, (40, 70, 40), respawn_btn_rect, 3, border_radius=8)
        
        btn_text = font.render("RESPAWN / RESET", True, TEXT_COLOR)
        screen.blit(btn_text, (resp_btn_rect.centerx - btn_text.get_width() // 2, resp_btn_rect.centery - btn_text.get_height() // 2))

        pygame.display.flip()
        clock.tick(FPS)
        await asyncio.sleep(0)

    pygame.quit()

if __name__ == "__main__":
    asyncio.run(main())