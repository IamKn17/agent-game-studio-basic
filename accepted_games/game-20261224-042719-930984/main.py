import pygame
import random
import asyncio

# Initialize Pygame
pygame.init()

# Constants
WIDTH = 800
HEIGHT = 600
FPS = 60

# Colors
SKY_TOP = (15, 20, 45)
SKY_BOTTOM = (45, 60, 90)
GROUND_COLOR = (30, 30, 40)
GROUND_LINE = (0, 255, 200)
PLAYER_COLOR = (0, 255, 180)
OBSTACLE_COLOR = (255, 60, 90)
TEXT_COLOR = (255, 255, 255)
UI_BG = (20, 25, 35, 200)

class Player:
    def __init__(self):
        self.width = 40
        self.height = 50
        self.x = 100
        self.y = HEIGHT - 100 - self.height
        self.vy = 0
        self.jump_force = -13
        self.gravity = 0.6
        self.is_grounded = True

    def jump(self):
        if self.is_grounded:
            self.vy = self.jump_force
            self.is_grounded = False

    def update(self):
        self.vy += self.gravity
        self.y += self.vy

        ground_level = HEIGHT - 100 - self.height
        if self.y >= ground_level:
            self.y = ground_level
            self.vy = 0
            self.is_grounded = True

    def draw(self, surface):
        # Draw player body with a slight lean or glow
        pygame.draw.rect(surface, PLAYER_COLOR, (int(self.x), int(self.y), self.width, self.height), border_radius=6)
        # Inner detail for visual appeal
        pygame.draw.rect(surface, (255, 255, 255), (int(self.x + 8), int(self.y + 8), 10, 15), border_radius=3)

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

class Obstacle:
    def __init__(self, x, speed):
        self.width = random.randint(25, 45)
        self.height = random.randint(35, 75)
        self.x = x
        self.y = HEIGHT - 100 - self.height
        self.speed = speed

    def update(self):
        self.x -= self.speed

    def draw(self, surface):
        pygame.draw.rect(surface, OBSTACLE_COLOR, (int(self.x), int(self.y), self.width, self.height), border_radius=4)
        # Warning top line
        pygame.draw.line(surface, (255, 255, 255), (self.x, self.y), (self.x + self.width, self.y), 3)

    def get_rect(self):
        return pygame.Rect(self.x, self.y, self.width, self.height)

async def main():
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Ascent Runner")
    clock = pygame.time.Clock()

    font_large = pygame.font.SysFont(None, 48)
    font_med = pygame.font.SysFont(None, 32)
    font_small = pygame.font.SysFont(None, 24)

    # Game States: 'START', 'PLAYING', 'GAME_OVER'
    game_state = 'START'

    score = 0.0
    high_score = 0
    base_speed = 6.0
    speed = base_speed
    spawn_timer = 0
    spawn_interval = 90  # frames

    player = Player()
    obstacles = []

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
                        score = 0.0
                        speed = base_speed
                        obstacles.clear()
                        player = Player()
                    elif game_state == 'GAME_OVER':
                        game_state = 'PLAYING'
                        score = 0.0
                        speed = base_speed
                        obstacles.clear()
                        player = Player()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1: # Left click
                    if game_state == 'PLAYING':
                        player.jump()
                    elif game_state == 'START':
                        game_state = 'PLAYING'
                        score = 0.0
                        speed = base_speed
                        obstacles.clear()
                        player = Player()
                    elif game_state == 'GAME_OVER':
                        game_state = 'PLAYING'
                        score = 0.0
                        speed = base_speed
                        obstacles.clear()
                        player = Player()

        # Update Game Logic
        if game_state == 'PLAYING':
            # Increase speed progressively over time
            speed = base_speed + (score / 150.0)
            score += 0.1

            player.update()

            # Spawn obstacles
            spawn_timer += 1
            # Interval gets slightly shorter as speed increases, clamped for playability
            current_interval = max(45, int(spawn_interval - (speed * 2)))
            if spawn_timer >= current_interval:
                spawn_timer = 0
                obstacles.append(Obstacle(WIDTH + 50, speed))

            # Update obstacles
            for obs in obstacles[:]:
                obs.speed = speed
                obs.update()
                if obs.x + obs.width < 0:
                    obstacles.remove(obs)

            # Collision Detection
            player_rect = player.get_rect()
            for obs in obstacles:
                if player_rect.colliderect(obs.get_rect()):
                    game_state = 'GAME_OVER'
                    if int(score) > high_score:
                        high_score = int(score)

        # Drawing
        # 1. Background gradient (vertical lines)
        for y in range(0, HEIGHT - 100, 2):
            inter = y / (HEIGHT - 100)
            r = int(SKY_TOP[0] * (1 - inter) + SKY_BOTTOM[0] * inter)
            g = int(SKY_TOP[1] * (1 - inter) + SKY_BOTTOM[1] * inter)
            b = int(SKY_TOP[2] * (1 - inter) + SKY_BOTTOM[2] * inter)
            pygame.draw.line(screen, (r, g, b), (0, y), (WIDTH, y), 2)

        # 2. Ground
        pygame.draw.rect(screen, GROUND_COLOR, (0, HEIGHT - 100, WIDTH, 100))
        pygame.draw.line(screen, GROUND_LINE, (0, HEIGHT - 100), (WIDTH, HEIGHT - 100), 4)

        # 3. Entities
        player.draw(screen)
        for obs in obstacles:
            obs.draw(screen)

        # 4. UI Elements
        score_surface = font_med.render(f"SCORE: {int(score)}", True, TEXT_COLOR)
        high_score_surface = font_small.render(f"HIGH SCORE: {high_score}", True, (180, 180, 200))
        
        screen.blit(score_surface, (WIDTH - 180, 20))
        screen.blit(high_score_surface, (WIDTH - 180, 50))

        # State Overlays
        if game_state == 'START':
            # Semi-transparent overlay
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((10, 15, 25, 200))
            screen.blit(overlay, (0, 0))

            title_surf = font_large.render("ASCENT RUNNER", True, GROUND_LINE)
            inst_surf = font_med.render("Press SPACEBAR or Click to Jump & Start", True, TEXT_COLOR)
            rule_surf = font_small.render("Avoid obstacles as speed increases endlessly!", True, (200, 200, 200))

            screen.blit(title_surf, (WIDTH // 2 - title_surf.get_width() // 2, HEIGHT // 2 - 60))
            screen.blit(inst_surf, (WIDTH // 2 - inst_surf.get_width() // 2, HEIGHT // 2))
            screen.blit(rule_surf, (WIDTH // 2 - rule_surf.get_width() // 2, HEIGHT // 2 + 40))

        elif game_state == 'GAME_OVER':
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((20, 10, 15, 200))
            screen.blit(overlay, (0, 0))

            go_surf = font_large.render("GAME OVER", True, OBSTACLE_COLOR)
            final_score_surf = font_med.render(f"Final Score: {int(score)}", True, TEXT_COLOR)
            restart_surf = font_small.render("Press Spacebar or Click to Try Again", True, (200, 200, 200))

            screen.blit(go_surf, (WIDTH // 2 - go_surf.get_width() // 2, HEIGHT // 2 - 60))
            screen.blit(final_score_surf, (WIDTH // 2 - final_score_surf.get_width() // 2, HEIGHT // 2 - 10))
            screen.blit(restart_surf, (WIDTH // 2 - restart_surf.get_width() // 2, HEIGHT // 2 + 40))

        pygame.display.flip()
        clock.tick(FPS)
        await asyncio.sleep(0)

    pygame.quit()

asyncio.run(main())