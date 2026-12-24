import asyncio
import random
import sys
import pygame

# Initialize Pygame
pygame.init()

# Screen dimensions
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

# Colors
BLACK = (10, 10, 25)
WHITE = (255, 255, 255)
CYAN = (0, 220, 255)
RED = (255, 50, 80)
YELLOW = (255, 220, 0)
GREEN = (50, 255, 100)
GRAY = (100, 100, 120)

class CosmicDefender:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Cosmic Defender")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Arial", 24)
        self.big_font = pygame.font.SysFont("Arial", 48, bold=True)

        self.reset_game()

    def reset_game(self):
        self.score = 0
        self.lives = 3
        self.game_over = False

        # Player setup
        self.player_width = 50
        self.player_height = 30
        self.player_x = SCREEN_WIDTH // 2 - self.player_width // 2
        self.player_y = SCREEN_HEIGHT - 60
        self.player_speed = 7

        # Entities
        self.bullets = []
        self.enemies = []
        self.stars = [{"x": random.randint(0, SCREEN_WIDTH), "y": random.randint(0, SCREEN_HEIGHT), "speed": random.uniform(0.5, 2.0), "size": random.randint(1, 3)} for _ in range(50)]

        # Spawning timers
        self.enemy_spawn_timer = 0
        self.enemy_spawn_interval = 45 # frames

        # Controls state
        self.move_left = False
        self.move_right = False
        self.space_pressed = False

        # Restart button rect for UI
        self.restart_btn_rect = pygame.Rect(SCREEN_WIDTH // 2 - 75, SCREEN_HEIGHT // 2 + 50, 150, 40)

    def handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    self.move_left = True
                elif event.key == pygame.K_RIGHT:
                    self.move_right = True
                elif event.key == pygame.K_SPACE:
                    if not self.game_over:
                        self.fire_bullet()
                    else:
                        self.reset_game()
                elif event.key == pygame.K_r:
                    self.reset_game()

            elif event.type == pygame.KEYUP:
                if event.key == pygame.K_LEFT:
                    self.move_left = False
                elif event.key == pygame.K_RIGHT:
                    self.move_right = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if self.game_over and event.button == 1:
                    if self.restart_btn_rect.collidepoint(event.pos):
                        self.reset_game()

    def fire_bullet(self):
        bullet_x = self.player_x + self.player_width // 2 - 3
        bullet_y = self.player_y
        self.bullets.append({"x": bullet_x, "y": bullet_y, "width": 6, "height": 15, "speed": 10})

    def update(self):
        # Update background starfield
        for star in self.stars:
            star["y"] += star["speed"]
            if star["y"] > SCREEN_HEIGHT:
                star["y"] = 0
                star["x"] = random.randint(0, SCREEN_WIDTH)

        if self.game_over:
            return

        # Player movement
        if self.move_left:
            self.player_x -= self.player_speed
        if self.move_right:
            self.player_x += self.player_speed

        # Boundaries
        if self.player_x < 10:
            self.player_x = 10
        elif self.player_x > SCREEN_WIDTH - self.player_width - 10:
            self.player_x = SCREEN_WIDTH - self.player_width - 10

        # Update bullets
        for bullet in self.bullets[:]:
            bullet["y"] -= bullet["speed"]
            if bullet["y"] < 0:
                self.bullets.remove(bullet)

        # Spawn enemies
        self.enemy_spawn_timer += 1
        if self.enemy_spawn_timer >= self.enemy_spawn_interval:
            self.enemy_spawn_timer = 0
            e_width = 40
            e_height = 30
            e_x = random.randint(20, SCREEN_WIDTH - e_width - 20)
            e_y = -e_height
            e_speed = random.uniform(2.0, 4.0) + (self.score / 500) # Slightly increase speed over time
            self.enemies.append({"x": e_x, "y": e_y, "width": e_width, "height": e_height, "speed": e_speed})

        # Update enemies
        player_rect = pygame.Rect(self.player_x, self.player_y, self.player_width, self.player_height)

        for enemy in self.enemies[:]:
            enemy["y"] += enemy["speed"]

            enemy_rect = pygame.Rect(enemy["x"], enemy["y"], enemy["width"], enemy["height"])

            # Check collision with player
            if enemy_rect.colliderect(player_rect):
                self.enemies.remove(enemy)
                self.lives -= 1
                if self.lives <= 0:
                    self.game_over = True
                continue

            # Check if enemy reached bottom
            if enemy["y"] > SCREEN_HEIGHT:
                self.enemies.remove(enemy)
                self.lives -= 1
                if self.lives <= 0:
                    self.game_over = True
                continue

            # Check collision with bullets
            for bullet in self.bullets[:]:
                bullet_rect = pygame.Rect(bullet["x"], bullet["y"], bullet["width"], bullet["height"])
                if enemy_rect.colliderect(bullet_rect):
                    if enemy in self.enemies:
                        self.enemies.remove(enemy)
                    if bullet in self.bullets:
                        self.bullets.remove(bullet)
                    self.score += 100
                    break

    def draw(self):
        self.screen.fill(BLACK)

        # Draw stars
        for star in self.stars:
            pygame.draw.circle(self.screen, GRAY, (int(star["x"]), int(star["y"])), star["size"])

        # Draw player spaceship
        p_x = self.player_x
        p_y = self.player_y
        # Body
        pygame.draw.polygon(self.screen, CYAN, [
            (p_x + self.player_width // 2, p_y),
            (p_x, p_y + self.player_height),
            (p_x + self.player_width, p_y + self.player_height)
        ])
        # Cockpit window
        pygame.draw.polygon(self.screen, WHITE, [
            (p_x + self.player_width // 2, p_y + 8),
            (p_x + 12, p_y + self.player_height - 6),
            (p_x + self.player_width - 12, p_y + self.player_height - 6)
        ])

        # Draw bullets
        for bullet in self.bullets:
            pygame.draw.rect(self.screen, YELLOW, (bullet["x"], bullet["y"], bullet["width"], bullet["height"]))

        # Draw enemies
        for enemy in self.enemies:
            e_x, e_y = enemy["x"], enemy["y"]
            w, h = enemy["width"], enemy["height"]
            # Alien body
            pygame.draw.rect(self.screen, RED, (e_x, e_y + 10, w, h - 15), border_radius=5)
            pygame.draw.ellipse(self.screen, (255, 150, 150), (e_x + 5, e_y, w - 10, 15))
            # Eyes
            pygame.draw.circle(self.screen, WHITE, (e_x + 12, e_y + 12), 3)
            pygame.draw.circle(self.screen, WHITE, (e_x + w - 12, e_y + 12), 3)

        # Draw UI elements
        score_surface = self.font.render(f"Score: {self.score}", True, WHITE)
        lives_surface = self.font.render(f"Lives: {self.lives}", True, GREEN)
        self.screen.blit(score_surface, (20, 20))
        self.screen.blit(lives_surface, (SCREEN_WIDTH - 120, 20))

        # Game Over Overlay
        if self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            self.screen.blit(overlay, (0, 0))

            go_surface = self.big_font.render("GAME OVER", True, RED)
            go_rect = go_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
            self.screen.blit(go_surface, go_rect)

            final_score_surface = self.font.render(f"Final Score: {self.score}", True, WHITE)
            fs_rect = final_score_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(final_score_surface, fs_rect)

            # Restart Button
            pygame.draw.rect(self.screen, CYAN, self.restart_btn_rect, border_radius=8)
            restart_text = self.font.render("Restart", True, BLACK)
            rt_rect = restart_text.get_rect(center=self.restart_btn_rect.center)
            self.screen.blit(restart_text, rt_rect)

        pygame.display.flip()

async def main():
    game = CosmicDefender()
    while True:
        game.handle_input()
        game.update()
        game.draw()
        game.clock.tick(60)
        await asyncio.sleep(0)

if __name__ == "__main__":
    asyncio.run(main())