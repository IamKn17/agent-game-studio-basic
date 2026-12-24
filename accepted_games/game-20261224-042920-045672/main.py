import pygame
import random
import math
import asyncio

# Initialize Pygame
pygame.init()
pygame.font.init()

# Constants
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Colors
SKY_TOP = (20, 30, 60)
SKY_BOTTOM = (100, 149, 237)
GROUND_COLOR = (46, 139, 87)
GROUND_LINE = (34, 110, 68)
PLAYER_COLOR = (255, 215, 0)
PLAYER_EYE = (30, 30, 30)
OBSTACLE_COLOR = (220, 20, 60)
TEXT_COLOR = (255, 255, 255)
PANEL_BG = (0, 0, 0, 150)

class Particle:
    def __init__(self, x, y, color, velocity, size, life):
        self.x = x
        self.y = y
        self.color = color
        self.vx, self.vy = velocity
        self.size = size
        self.life = life
        self.max_life = life

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        if self.size > 0.2:
            self.size -= 0.1

    def draw(self, surface):
        if self.life > 0:
            alpha = int((self.life / self.max_life) * 255)
            surf = pygame.Surface((int(self.size*2), int(self.size*2)), pygame.SRCALPHA)
            pygame.draw.circle(surf, (*self.color, alpha), (int(self.size), int(self.size)), int(self.size))
            surface.blit(surf, (int(self.x - self.size), int(self.y - self.size)))

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 30
        self.height = 40
        self.vy = 0
        self.jump_force = -11.5
        self.double_jump_force = -10.0
        self.gravity = 0.55
        self.is_grounded = False
        self.jumps_left = 2
        self.squish = 1.0

    def get_rect(self):
        # Slightly smaller hitbox for fairness
        return pygame.Rect(self.x + 5, self.y + (1 - self.squish) * self.height, self.width - 10, self.height * self.squish - 2)

    def jump(self, particles):
        if self.jumps_left > 0:
            if self.is_grounded:
                self.vy = self.jump_force
                self.jumps_left = 1
                self.is_grounded = False
                self.squish = 0.7
                # Jump dust
                for _ in range(8):
                    particles.append(Particle(self.x + self.width/2, self.y + self.height, (200, 200, 200), (random.uniform(-2, 2), random.uniform(-1, 0)), random.randint(3, 5), 20))
            elif self.jumps_left == 1:
                self.vy = self.double_jump_force
                self.jumps_left = 0
                self.squish = 1.3
                # Double jump burst
                for _ in range(12):
                    angle = random.uniform(0, math.pi * 2)
                    speed = random.uniform(1, 4)
                    particles.append(Particle(self.x + self.width/2, self.y + self.height/2, (255, 255, 100), (math.cos(angle)*speed, math.sin(angle)*speed), random.randint(3, 6), 25))

    def update(self, ground_y, particles):
        # Apply gravity
        self.vy += self.gravity
        self.y += self.vy

        # Ground collision
        if self.y + self.height >= ground_y:
            self.y = ground_y - self.height
            self.vy = 0
            self.is_grounded = True
            self.jumps_left = 2

        # Recover squish
        if self.squish < 1.0:
            self.squish += 0.05
            if self.squish > 1.0: self.squish = 1.0
        elif self.squish > 1.0:
            self.squish -= 0.05
            if self.squish < 1.0: self.squish = 1.0

        # Running particle trail when grounded
        if self.is_grounded and random.random() < 0.3:
            particles.append(Particle(self.x + 5, ground_y, (150, 200, 150), (random.uniform(-1, 0), random.uniform(-0.5, 0)), random.randint(2, 4), 15))

    def draw(self, surface):
        draw_height = self.height * self.squish
        draw_width = self.width / self.squish
        draw_y = self.y + (self.height - draw_height)
        draw_x = self.x - (draw_width - self.width) / 2

        # Body
        pygame.draw.rect(surface, PLAYER_COLOR, (draw_x, draw_y, draw_width, draw_height), border_radius=6)
        # Eye
        eye_x = draw_x + draw_width * 0.65
        eye_y = draw_y + draw_height * 0.3
        pygame.draw.circle(surface, PLAYER_EYE, (int(eye_x), int(eye_y)), 4)

class Obstacle:
    def __init__(self, x, ground_y):
        self.width = random.randint(25, 45)
        self.height = random.randint(30, 65)
        self.x = x
        self.y = ground_y - self.height
        self.passed = False

    def get_rect(self):
        return pygame.Rect(self.x + 4, self.y + 4, self.width - 8, self.height - 4)

    def update(self, speed):
        self.x -= speed

    def draw(self, surface):
        # Draw spike / block obstacle
        points = [
            (self.x, self.y + self.height),
            (self.x + self.width / 2, self.y),
            (self.x + self.width, self.y + self.height)
        ]
        pygame.draw.polygon(surface, OBSTACLE_COLOR, points)
        pygame.draw.polygon(surface, (150, 10, 40), points, 3)

class Background:
    def __init__(self):
        self.stars = []
        for _ in range(50):
            self.stars.append({
                'x': random.randint(0, SCREEN_WIDTH),
                'y': random.randint(0, int(SCREEN_HEIGHT * 0.6)),
                'size': random.randint(1, 3),
                'speed': random.uniform(0.1, 0.4)
            })
        
        self.clouds = []
        for _ in range(5):
            self.clouds.append({
                'x': random.randint(0, SCREEN_WIDTH),
                'y': random.randint(50, 250),
                'width': random.randint(80, 150),
                'speed': random.uniform(0.5, 1.2)
            })

    def update(self, base_speed):
        for star in self.stars:
            star['x'] -= star['speed'] * (base_speed * 0.2)
            if star['x'] < 0:
                star['x'] = SCREEN_WIDTH
                star['y'] = random.randint(0, int(SCREEN_HEIGHT * 0.6))

        for cloud in self.clouds:
            cloud['x'] -= cloud['speed'] * (base_speed * 0.4)
            if cloud['x'] + cloud['width'] < 0:
                cloud['x'] = SCREEN_WIDTH + random.randint(20, 100)
                cloud['y'] = random.randint(50, 250)

    def draw(self, surface):
        # Gradient sky
        for y in range(int(SCREEN_HEIGHT * 0.75)):
            interp = y / (SCREEN_HEIGHT * 0.75)
            color = (
                int(SKY_TOP[0] * (1 - interp) + SKY_BOTTOM[0] * interp),
                int(SKY_TOP[1] * (1 - interp) + SKY_BOTTOM[1] * interp),
                int(SKY_TOP[2] * (1 - interp) + SKY_BOTTOM[2] * interp)
            )
            pygame.draw.line(surface, color, (0, y), (SCREEN_WIDTH, y))

        # Stars
        for star in self.stars:
            pygame.draw.circle(surface, (255, 255, 255), (int(star['x']), int(star['y'])), star['size'])

        # Clouds
        for cloud in self.clouds:
            surf = pygame.Surface((cloud['width'], 40), pygame.SRCALPHA)
            pygame.draw.ellipse(surf, (255, 255, 255, 50), (0, 0, cloud['width'], 40))
            surface.blit(surf, (cloud['x'], cloud['y']))

async def main():
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Skyward Dash")
    clock = pygame.time.Clock()

    font_sm = pygame.font.SysFont("Arial", 20)
    font_md = pygame.font.SysFont("Arial", 28, bold=True)
    font_lg = pygame.font.SysFont("Arial", 48, bold=True)

    ground_y = SCREEN_HEIGHT - 120

    # Game States: 'START', 'PLAYING', 'GAMEOVER'
    game_state = 'START'

    score = 0
    high_score = 0
    game_speed = 6.0
    initial_speed = 6.0
    speed_increment = 0.0008

    player = Player(100, ground_y - 40)
    obstacles = []
    particles = []
    bg = Background()
    spawn_timer = 0
    spawn_interval = 90 # frames

    def reset_game():
        nonlocal score, game_speed, obstacles, particles, spawn_timer, spawn_interval
        score = 0
        game_speed = initial_speed
        player.x = 100
        player.y = ground_y - 40
        player.vy = 0
        player.is_grounded = True
        player.jumps_left = 2
        obstacles.clear()
        particles.clear()
        spawn_timer = 0
        spawn_interval = 90

    running = True
    while running:
        # --- Event Handling ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if game_state == 'START':
                        game_state = 'PLAYING'
                        reset_game()
                    elif game_state == 'PLAYING':
                        player.jump(particles)
                    elif game_state == 'GAMEOVER':
                        game_state = 'PLAYING'
                        reset_game()
                elif event.key == pygame.K_ESCAPE:
                    running = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1: # Left click
                    if game_state == 'START':
                        game_state = 'PLAYING'
                        reset_game()
                    elif game_state == 'PLAYING':
                        player.jump(particles)
                    elif game_state == 'GAMEOVER':
                        game_state = 'PLAYING'
                        reset_game()

        # --- Updates ---
        if game_state == 'PLAYING':
            # Increase speed and score over time
            game_speed += speed_increment
            score += game_speed / 60.0

            bg.update(game_speed)
            player.update(ground_y, particles)

            # Spawn Obstacles
            spawn_timer += 1
            # Adjust spawn interval based on current speed
            current_interval = max(45, int(spawn_interval - (game_speed * 2.5)))
            if spawn_timer >= current_interval:
                spawn_timer = 0
                # Add random variation to next interval
                spawn_interval = random.randint(70, 110)
                obstacles.append(Obstacle(SCREEN_WIDTH + random.randint(0, 50), ground_y))

            # Update Obstacles
            for obs in obstacles[:]:
                obs.update(game_speed)
                if obs.x + obs.width < 0:
                    obstacles.remove(obs)

            # Update Particles
            for p in particles[:]:
                p.update()
                if p.life <= 0:
                    particles.remove(p)

            # Collision Detection
            player_rect = player.get_rect()
            for obs in obstacles:
                if player_rect.colliderect(obs.get_rect()):
                    game_state = 'GAMEOVER'
                    if score > high_score:
                        high_score = score
                    # Collision explosion particles
                    for _ in range(30):
                        angle = random.uniform(0, math.pi * 2)
                        speed = random.uniform(2, 7)
                        particles.append(Particle(player.x + player.width/2, player.y + player.height/2, OBSTACLE_COLOR, (math.cos(angle)*speed, math.sin(angle)*speed), random.randint(4, 8), 40))
                    break

        elif game_state == 'START' or game_state == 'GAMEOVER':
            bg.update(initial_speed * 0.5)
            for p in particles[:]:
                p.update()
                if p.life <= 0:
                    particles.remove(p)

        # --- Drawing ---
        screen.fill(SKY_BOTTOM)
        bg.draw(screen)

        # Draw Ground
        pygame.draw.rect(screen, GROUND_COLOR, (0, ground_y, SCREEN_WIDTH, SCREEN_HEIGHT - ground_y))
        pygame.draw.rect(screen, GROUND_LINE, (0, ground_y, SCREEN_WIDTH, 8))

        # Draw Obstacles
        for obs in obstacles:
            obs.draw(screen)

        # Draw Player
        player.draw(screen)

        # Draw Particles
        for p in particles:
            p.draw(screen)

        # UI Elements
        if game_state == 'PLAYING':
            score_surf = font_md.render(f"Score: {int(score)}", True, TEXT_COLOR)
            speed_surf = font_sm.render(f"Speed: {game_speed:.1f}x", True, (200, 220, 255))
            high_surf = font_sm.render(f"High Score: {int(high_score)}", True, (220, 220, 220))

            screen.blit(score_surf, (20, 20))
            screen.blit(high_surf, (20, 55))
            screen.blit(speed_surf, (SCREEN_WIDTH - speed_surf.get_width() - 20, 20))

        elif game_state == 'START':
            # Overlay panel
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 160))
            screen.blit(overlay, (0, 0))

            title_surf = font_lg.render("SKYWARD DASH", True, (255, 215, 0))
            inst_surf = font_md.render("Press SPACE or CLICK to Jump & Double Jump", True, TEXT_COLOR)
            start_surf = font_sm.render("Press Space or Click to Start", True, (180, 220, 180))

            screen.blit(title_surf, (SCREEN_WIDTH//2 - title_surf.get_width()//2, SCREEN_HEIGHT//2 - 90))
            screen.blit(inst_surf, (SCREEN_WIDTH//2 - inst_surf.get_width()//2, SCREEN_HEIGHT//2 - 20))
            screen.blit(start_surf, (SCREEN_WIDTH//2 - start_surf.get_width()//2, SCREEN_HEIGHT//2 + 40))

        elif game_state == 'GAMEOVER':
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((20, 0, 0, 180))
            screen.blit(overlay, (0, 0))

            over_surf = font_lg.render("GAME OVER", True, (255, 70, 70))
            final_score = font_md.render(f"Final Score: {int(score)}", True, TEXT_COLOR)
            best_score = font_sm.render(f"High Score: {int(high_score)}", True, (220, 220, 220))
            restart_surf = font_sm.render("Press Space or Click to Play Again", True, (255, 255, 255))

            screen.blit(over_surf, (SCREEN_WIDTH//2 - over_surf.get_width()//2, SCREEN_HEIGHT//2 - 100))
            screen.blit(final_score, (SCREEN_WIDTH//2 - final_score.get_width()//2, SCREEN_HEIGHT//2 - 35))
            screen.blit(best_score, (SCREEN_WIDTH//2 - best_score.get_width()//2, SCREEN_HEIGHT//2 + 5))
            screen.blit(restart_surf, (SCREEN_WIDTH//2 - restart_surf.get_width()//2, SCREEN_HEIGHT//2 + 60))

        pygame.display.flip()
        clock.tick(FPS)
        await asyncio.sleep(0)

    pygame.quit()

asyncio.run(main())