import asyncio
import random
import pygame

# Initialize Pygame
pygame.init()
pygame.font.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colors
BG_COLOR = (15, 15, 25)
GROUND_COLOR = (40, 40, 60)
PLAYER_COLOR = (0, 255, 150)
OBSTACLE_COLOR = (255, 60, 90)
TEXT_COLOR = (240, 240, 250)
ACCENT_COLOR = (0, 200, 255)

class Player:
    def __init__(self):
        self.width = 40
        self.height = 50
        self.x = 100
        self.y = SCREEN_HEIGHT - 100 - self.height
        self.vel_y = 0
        self.gravity = 0.8
        self.jump_force = -14
        self.is_grounded = True

    def jump(self):
        if self.is_grounded:
            self.vel_y = self.jump_force
            self.is_grounded = False

    def update(self):
        self.vel_y += self.gravity
        self.y += self.vel_y

        # Ground collision
        ground_level = SCREEN_HEIGHT - 100 - self.height
        if self.y >= ground_level:
            self.y = ground_level
            self.vel_y = 0
            self.is_grounded = True

    def draw(self, surface):
        # Draw player body
        pygame.draw.rect(surface, PLAYER_COLOR, (self.x, self.y, self.width, self.height), border_radius=6)
        # Inner detail to show 'running' feel
        pygame.draw.rect(surface, (255, 255, 255), (self.x + 22, self.y + 10, 8, 12), border_radius=3)

class Obstacle:
    def __init__(self, speed):
        self.width = random.randint(25, 45)
        self.height = random.randint(35, 70)
        self.x = SCREEN_WIDTH + self.width
        self.y = SCREEN_HEIGHT - 100 - self.height
        self.speed = speed

    def update(self, game_speed):
        self.x -= self.speed * game_speed

    def draw(self, surface):
        pygame.draw.rect(surface, OBSTACLE_COLOR, (self.x, self.y, self.width, self.height), border_radius=4)
        # Danger stripe
        pygame.draw.line(surface, (255, 255, 255), (self.x + 5, self.y + 5), (self.x + self.width - 5, self.y + self.height - 5), 3)

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

async def main():
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Endless Ascension")
    clock = pygame.time.Clock()

    font_sm = pygame.font.SysFont("Arial", 20)
    font_md = pygame.font.SysFont("Arial", 28, bold=True)
    font_lg = pygame.font.SysFont("Arial", 48, bold=True)

    # Game States: 'START', 'PLAYING', 'GAME_OVER'
    game_state = 'START'

    # Game variables
    score = 0
    high_score = 0
    game_speed = 1.0
    spawn_timer = 0
    spawn_interval = 90  # frames

    player = Player()
    obstacles = []

    def reset_game():
        nonlocal score, game_speed, spawn_timer, spawn_interval, obstacles, player
        score = 0
        game_speed = 1.0
        spawn_timer = 0
        spawn_interval = 90
        obstacles.clear()
        player = Player()

    running = True
    while running:
        # Event Handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if game_state == 'PLAYING':
                        player.jump()
                    elif game_state == 'START':
                        game_state = 'PLAYING'
                        reset_game()
                    elif game_state == 'GAME_OVER':
                        game_state = 'PLAYING'
                        reset_game()
                elif event.key == pygame.K_ESCAPE:
                    running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    if game_state == 'PLAYING':
                        player.jump()
                    elif game_state == 'START':
                        game_state = 'PLAYING'
                        reset_game()
                    elif game_state == 'GAME_OVER':
                        # Check if restart button clicked
                        mouse_pos = pygame.mouse.get_pos()
                        btn_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 + 50, 200, 50)
                        if btn_rect.collidepoint(mouse_pos) or True: # Clicking anywhere restarts on game over screen for better UX
                            game_state = 'PLAYING'
                            reset_game()

        # Update Logic
        if game_state == 'PLAYING':
            # Increase game speed continuously over time
            game_speed += 0.0005
            
            # Update player
            player.update()

            # Spawn obstacles
            spawn_timer += 1
            # Interval decreases slightly as speed increases to ramp up difficulty
            current_spawn_interval = max(35, int(spawn_interval / (game_speed ** 0.5)))
            if spawn_timer >= current_spawn_interval:
                spawn_timer = 0
                obstacles.append(Obstacle(speed=6))

            # Update obstacles
            player_rect = pygame.Rect(player.x, player.y, player.width, player.height)
            for obs in obstacles[:]:
                obs.update(game_speed)
                if obs.x + obs.width < 0:
                    obstacles.remove(obs)
                    score += 10
                
                # Collision check
                if player_rect.colliderect(obs.get_rect()):
                    game_state = 'GAME_OVER'
                    if score > high_score:
                        high_score = score

        # Drawing
        screen.fill(BG_COLOR)

        # Draw ground
        pygame.draw.rect(screen, GROUND_COLOR, (0, SCREEN_HEIGHT - 100, SCREEN_WIDTH, 100))
        pygame.draw.line(screen, ACCENT_COLOR, (0, SCREEN_HEIGHT - 100), (SCREEN_WIDTH, SCREEN_HEIGHT - 100), 3)

        # Draw entities
        player.draw(screen)
        for obs in obstacles:
            obs.draw(screen)

        # Draw UI
        score_surf = font_md.render(f"Score: {int(score)}", True, TEXT_COLOR)
        high_score_surf = font_sm.render(f"High Score: {int(high_score)}", True, (180, 180, 200))
        speed_surf = font_sm.render(f"Speed: {game_speed:.2f}x", True, ACCENT_COLOR)

        screen.blit(score_surf, (20, 20))
        screen.blit(high_score_surf, (20, 60))
        screen.blit(speed_surf, (SCREEN_WIDTH - 150, 20))

        # Overlay Screens
        if game_state == 'START':
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((15, 15, 25, 200))
            screen.blit(overlay, (0, 0))

            title_surf = font_lg.render("ENDLESS ASCENSION", True, ACCENT_COLOR)
            inst_surf = font_md.render("Press SPACE or CLICK to Jump & Start", True, TEXT_COLOR)
            
            screen.blit(title_surf, (SCREEN_WIDTH // 2 - title_surf.get_width() // 2, SCREEN_HEIGHT // 2 - 60))
            screen.blit(inst_surf, (SCREEN_WIDTH // 2 - inst_surf.get_width() // 2, SCREEN_HEIGHT // 2 + 10))

        elif game_state == 'GAME_OVER':
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((10, 10, 15, 220))
            screen.blit(overlay, (0, 0))

            go_surf = font_lg.render("GAME OVER", True, OBSTACLE_COLOR)
            final_score_surf = font_md.render(f"Final Score: {int(score)}", True, TEXT_COLOR)
            
            # Restart Button
            btn_rect = pygame.Rect(SCREEN_WIDTH // 2 - 110, SCREEN_HEIGHT // 2 + 40, 220, 50)
            pygame.draw.rect(screen, ACCENT_COLOR, btn_rect, border_radius=8)
            btn_text = font_md.render("PLAY AGAIN", True, (15, 15, 25))

            screen.blit(go_surf, (SCREEN_WIDTH // 2 - go_surf.get_width() // 2, SCREEN_HEIGHT // 2 - 80))
            screen.blit(final_score_surf, (SCREEN_WIDTH // 2 - final_score_surf.get_width() // 2, SCREEN_HEIGHT // 2 - 20))
            screen.blit(btn_text, (btn_rect.centerx - btn_text.get_width() // 2, btn_rect.centery - btn_text.get_height() // 2))

        pygame.display.flip()
        clock.tick(FPS)
        await asyncio.sleep(0)

    pygame.quit()

asyncio.run(main())