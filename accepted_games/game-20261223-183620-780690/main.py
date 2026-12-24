import asyncio
import sys
import pygame

# Initialize Pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 800, 750
FPS = 60

# Colors (Minecraft Palette)
BG_COLOR = (44, 44, 44)
DIRT_BROWN = (121, 85, 58)
WOOD_PLANK = (156, 114, 69)
WOOD_DARK = (92, 64, 39)
SLOT_BG = (139, 139, 139)
SLOT_BORDER_DARK = (55, 55, 55)
SLOT_BORDER_LIGHT = (255, 255, 255)
BTN_BG = (116, 116, 116)
BTN_TOP = (198, 198, 198)
BTN_SHADOW = (55, 55, 55)
TEXT_WHITE = (255, 255, 255)
TEXT_SHADOW = (40, 40, 40)
PICKAXE_WOOD = (198, 134, 66)
PICKAXE_HEAD = (150, 110, 70)
SWORD_BLADE = (200, 220, 240)
SWORD_HANDLE = (100, 60, 30)

# Set up display
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Pixel Craft Tac Toe")
clock = pygame.time.Clock()

# Fonts
font_large = pygame.font.SysFont("Courier New", 32, bold=True)
font_med = pygame.font.SysFont("Courier New", 24, bold=True)
font_small = pygame.font.SysFont("Courier New", 18, bold=True)

# Game State
board = [["" for _ in range(3)] for _ in range(3)]
current_player = "X"  # "X" = Wooden Pickaxe, "O" = Iron Sword
scores = {"X": 0, "O": 0}
game_over = False
winner = None
winning_combo = []

# Restart Button
restart_button_rect = pygame.Rect(WIDTH // 2 - 120, HEIGHT - 80, 240, 50)

def draw_pixel_pickaxe(surface, rect):
    """Draws a pixelated wooden pickaxe inside a given rect."""
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    cx, cy = x + w // 2, y + h // 2
    
    # Scale based on rect size (assuming ~80x80)
    # Handle (diagonal)
    pygame.draw.line(surface, PICKAXE_WOOD, (cx - 15, cy + 20), (cx + 15, cy - 10), 6)
    # Head (crossbar)
    pygame.draw.line(surface, PICKAXE_HEAD, (cx - 20, cy - 20), (cx + 5, cy - 25), 8)
    pygame.draw.line(surface, PICKAXE_HEAD, (cx + 5, cy - 25), (cx + 20, cy - 10), 8)

def draw_pixel_sword(surface, rect):
    """Draws a pixelated iron sword inside a given rect."""
    x, y, w, h = rect.x, rect.y, rect.w, rect.h
    cx, cy = x + w // 2, y + h // 2
    
    # Blade
    pygame.draw.line(surface, SWORD_BLADE, (cx - 15, cy + 15), (cx + 15, cy - 15), 8)
    # Guard
    pygame.draw.line(surface, (180, 180, 180), (cx - 10, cy + 10), (cx + 10, cy - 10), 6)
    # Hilt / Handle
    pygame.draw.line(surface, SWORD_HANDLE, (cx - 12, cy + 12), (cx - 20, cy + 20), 5)

def draw_minecraft_button(surface, rect, text, hovered=False):
    """Draws an authentic-looking Minecraft GUI button."""
    bg_color = (150, 150, 150) if hovered else BTN_BG
    
    # Outer shadow
    pygame.draw.rect(surface, BTN_SHADOW, (rect.x, rect.y + 4, rect.w, rect.h))
    # Main body
    pygame.draw.rect(surface, bg_color, rect)
    
    # Inner border (top/left bright, bottom/right dark)
    pygame.draw.line(surface, BTN_TOP, rect.topleft, (rect.right, rect.top), 2)
    pygame.draw.line(surface, BTN_TOP, rect.topleft, (rect.left, rect.bottom), 2)
    pygame.draw.line(surface, BTN_SHADOW, (rect.left, rect.bottom), rect.bottomright, 2)
    pygame.draw.line(surface, BTN_SHADOW, (rect.right, rect.top), rect.bottomright, 2)
    
    # Text with shadow
    txt_surf = font_med.render(text, True, TEXT_WHITE)
    txt_shadow = font_med.render(text, True, TEXT_SHADOW)
    
    txt_rect = txt_surf.get_rect(center=rect.center)
    surface.blit(txt_shadow, (txt_rect.x + 2, txt_rect.y + 2))
    surface.blit(txt_surf, txt_rect)

def check_win():
    global winning_combo
    # Rows
    for r in range(3):
        if board[r][0] == board[r][1] == board[r][2] != "":
            winning_combo = [(r, 0), (r, 1), (r, 2)]
            return board[r][0]
    # Cols
    for c in range(3):
        if board[0][c] == board[1][c] == board[2][c] != "":
            winning_combo = [(0, c), (1, c), (2, c)]
            return board[0][c]
    # Diagonals
    if board[0][0] == board[1][1] == board[2][2] != "":
        winning_combo = [(0, 0), (1, 1), (2, 2)]
        return board[0][0]
    if board[0][2] == board[1][1] == board[2][0] != "":
        winning_combo = [(0, 2), (1, 1), (2, 0)]
        return board[0][2]
    
    return None

def check_draw():
    for r in range(3):
        for c in range(3):
            if board[r][c] == "":
                return False
    return True

def reset_game():
    global board, current_player, game_over, winner, winning_combo
    board = [["" for _ in range(3)] for _ in range(3)]
    current_player = "X"
    game_over = False
    winner = None
    winning_combo = []

async def main():
    global current_player, game_over, winner, scores

    grid_size = 100
    grid_start_x = WIDTH // 2 - (3 * grid_size) // 2
    grid_start_y = HEIGHT // 2 - (3 * grid_size) // 2 - 20

    running = True
    while running:
        mouse_pos = pygame.mouse.get_pos()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                pygame.quit()
                sys.exit()
                
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                # Check restart button
                if restart_button_rect.collidepoint(mouse_pos):
                    reset_game()
                elif not game_over:
                    # Check grid clicks
                    for r in range(3):
                        for c in range(3):
                            cell_rect = pygame.Rect(
                                grid_start_x + c * grid_size,
                                grid_start_y + r * grid_size,
                                grid_size, grid_size
                            )
                            if cell_rect.collidepoint(mouse_pos):
                                if board[r][c] == "":
                                    board[r][c] = current_player
                                    
                                    # Check Win/Draw
                                    w = check_win()
                                    if w:
                                        winner = w
                                        scores[w] += 1
                                        game_over = True
                                    elif check_draw():
                                        winner = "Draw"
                                        game_over = True
                                    else:
                                        current_player = "O" if current_player == "X" else "X"

        # --- DRAWING ---
        screen.fill(BG_COLOR)

        # Draw Title
        title_surf = font_large.render("PIXEL CRAFT TAC TOE", True, TEXT_WHITE)
        title_shadow = font_large.render("PIXEL CRAFT TAC TOE", True, TEXT_SHADOW)
        screen.blit(title_shadow, (WIDTH // 2 - title_surf.get_width() // 2 + 3, 23))
        screen.blit(title_surf, (WIDTH // 2 - title_surf.get_width() // 2, 20))

        # Draw Crafting Table Grid Background Panel
        table_panel = pygame.Rect(grid_start_x - 16, grid_start_y - 16, grid_size * 3 + 32, grid_size * 3 + 32)
        pygame.draw.rect(screen, WOOD_DARK, table_panel)
        pygame.draw.rect(screen, WOOD_PLANK, table_panel.inflate(-6, -6))

        # Draw Grid Slots (Minecraft Inventory Style)
        for r in range(3):
            for c in range(3):
                cx = grid_start_x + c * grid_size
                cy = grid_start_y + r * grid_size
                
                slot_rect = pygame.Rect(cx, cy, grid_size, grid_size)
                
                # Highlight winning cells
                is_winning_cell = (r, c) in winning_combo
                bg_col = (180, 160, 100) if is_winning_cell else SLOT_BG
                
                pygame.draw.rect(screen, bg_col, slot_rect)
                # Inset borders for slot depth
                pygame.draw.line(screen, SLOT_BORDER_DARK, slot_rect.topleft, slot_rect.topright, 3)
                pygame.draw.line(screen, SLOT_BORDER_DARK, slot_rect.topleft, slot_rect.bottomleft, 3)
                pygame.draw.line(screen, SLOT_BORDER_LIGHT, slot_rect.bottomleft, slot_rect.bottomright, 3)
                pygame.draw.line(screen, SLOT_BORDER_LIGHT, slot_rect.topright, slot_rect.bottomright, 3)

                # Draw Marks (Icons)
                inner_rect = slot_rect.inflate(-20, -20)
                if board[r][c] == "X":
                    draw_pixel_pickaxe(screen, inner_rect)
                elif board[r][c] == "O":
                    draw_pixel_sword(screen, inner_rect)

        # Draw Turn / Status Indicator & Scores
        score_y = grid_start_y + grid_size * 3 + 30
        
        # Player 1 Score & Info
        p1_text = font_small.render(f"P1 (Pickaxe): {scores['X']}", True, TEXT_WHITE)
        screen.blit(p1_text, (50, 30))
        
        # Player 2 Score & Info
        p2_text = font_small.render(f"P2 (Sword): {scores['O']}", True, TEXT_WHITE)
        screen.blit(p2_text, (WIDTH - p2_text.get_width() - 50, 30))

        if not game_over:
            turn_str = "Turn: Player 1 (Pickaxe)" if current_player == "X" else "Turn: Player 2 (Sword)"
            turn_surf = font_med.render(turn_str, True, (255, 230, 100))
            screen.blit(turn_surf, (WIDTH // 2 - turn_surf.get_width() // 2, score_y))
        else:
            if winner == "Draw":
                res_str = "It's a Draw! Crafting Table Full."
            else:
                res_str = f"Player 1 Wins!" if winner == "X" else f"Player 2 Wins!"
            res_surf = font_med.render(res_str, True, (100, 255, 100))
            screen.blit(res_surf, (WIDTH // 2 - res_surf.get_width() // 2, score_y))

        # Draw Restart Button
        btn_hovered = restart_button_rect.collidepoint(mouse_pos)
        draw_minecraft_button(screen, restart_button_rect, "NEW MATCH", btn_hovered)

        pygame.display.flip()
        clock.tick(FPS)
        await asyncio.sleep(0)

asyncio.run(main())