"""
Game Module - game.py
=====================
This module contains the main Game class that orchestrates all game logic.

HOW TO USE:
-----------
Import the Game class:
    from src.core.game import Game

Create and run the game:
    game = Game()
    game.run(screen)

The Game class manages:
- Game state (score, level, pause, game over)
- All game objects (player, enemies, bullets, effects)
- Spawning logic
- Collision detection
- Drawing/rendering
- Main game loop

CLASS STRUCTURE:
----------------
Game
├── __init__()      - Initialize all game objects and state
├── spawn_enemy()   - Create new enemies based on timer and level
├── check_collisions() - Handle all collision logic
├── draw_hud()      - Draw score, level, health display
├── draw_game_over() - Draw game over screen
├── reset()         - Reset game to initial state
└── run()           - Main game loop (events, update, draw)

DEPENDENCIES:
-------------
- pygame: Core game framework
- random: For enemy spawning chances
- settings: All configuration constants
- player: Player class
- bullet: Bullet class (used by player)
- enemies: Enemy and StrongEnemy classes
- effects: Star and Explosion classes
"""

import pygame
import random
from typing import Optional, TYPE_CHECKING
from src.config.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS,
    BLACK, WHITE, RED, GREEN, YELLOW,
    FONT_SMALL, FONT_LARGE,
    ENEMY_SPAWN_DELAY, MIN_SPAWN_DELAY,
    COLLISION_DAMAGE, ESCAPE_DAMAGE
)
from src.entities.player import Player
from src.entities.enemies import Enemy, StrongEnemy
from src.effects.effects import Star, Explosion

if TYPE_CHECKING:
    from ai_pipeline.controller import AIController, ControlCommand


class Game:
    """
    Main game controller class.
    
    Manages the entire game state and coordinates all game objects.
    Contains the main game loop with event handling, updates, and rendering.
    
    Attributes:
        player (Player): The player's spaceship
        bullets (list): Active bullets on screen
        enemies (list): Active enemies on screen
        stars (list): Background star objects
        explosions (list): Active explosion animations
        score (int): Current score
        level (int): Current difficulty level
        enemy_spawn_timer (int): Tracks time since last spawn
        enemy_spawn_delay (int): Milliseconds between spawns
        game_over (bool): Whether game has ended
        paused (bool): Whether game is paused
    """
    
    def __init__(self, controller: Optional["AIController"] = None):
        """
        Initialize the game with default state.
        
        Creates all game objects and sets initial values.
        Called at game start and when resetting after game over.
        """
        # Create player
        self.player = Player()
        self.controller = controller
        
        # Object lists - store all active game objects
        self.bullets = []      # Player projectiles
        self.enemies = []      # Enemy ships
        self.stars = [Star() for _ in range(50)]  # Background stars
        self.explosions = []   # Explosion effects
        
        # Game state
        self.score = 0
        self.level = 1
        
        # Enemy spawning
        self.enemy_spawn_timer = 0
        self.enemy_spawn_delay = ENEMY_SPAWN_DELAY
        
        # Game flags
        self.game_over = False
        self.paused = False

    def spawn_enemy(self):
        """
        Spawn new enemies based on timer and difficulty.
        
        Called every frame, but only spawns when enough time
        has passed. Chance of strong enemies increases with level.
        Spawn rate also increases (delay decreases) with level.
        """
        current_time = pygame.time.get_ticks()
        
        # Check if enough time has passed since last spawn
        if current_time - self.enemy_spawn_timer > self.enemy_spawn_delay:
            # Chance for strong enemy: 20% base + 5% per level
            strong_enemy_chance = 0.2 + (self.level * 0.05)
            
            if random.random() < strong_enemy_chance:
                self.enemies.append(StrongEnemy())
            else:
                self.enemies.append(Enemy())
            
            # Reset spawn timer
            self.enemy_spawn_timer = current_time
            
            # Increase difficulty: reduce spawn delay (min 500ms)
            self.enemy_spawn_delay = max(
                MIN_SPAWN_DELAY,
                ENEMY_SPAWN_DELAY - (self.level * 100)
            )

    def check_collisions(self):
        """
        Check and handle all collisions in the game.
        
        Three types of collisions:
        1. Bullet hits Enemy - damage enemy, remove bullet, score points
        2. Enemy hits Player - damage player, remove enemy
        3. Enemy escapes (reaches bottom) - damage player
        
        Uses pygame.Rect.colliderect() for collision detection.
        """
        # =================================================================
        # BULLET-ENEMY COLLISIONS
        # =================================================================
        for bullet in self.bullets[:]:  # [:] creates copy for safe removal
            for enemy in self.enemies[:]:
                if bullet.get_rect().colliderect(enemy.get_rect()):
                    # Damage enemy
                    enemy.health -= 1
                    
                    # Remove bullet
                    if bullet in self.bullets:
                        self.bullets.remove(bullet)
                    
                    # Check if enemy destroyed
                    if enemy.health <= 0:
                        # Create explosion at enemy position
                        self.explosions.append(Explosion(
                            enemy.x + enemy.width // 2,
                            enemy.y + enemy.height // 2
                        ))
                        
                        # Award points
                        self.score += enemy.points
                        
                        # Remove enemy
                        if enemy in self.enemies:
                            self.enemies.remove(enemy)
                        
                        # Level up every 100 points
                        self.level = self.score // 100 + 1
                    
                    break  # Bullet can only hit one enemy

        # =================================================================
        # PLAYER-ENEMY COLLISIONS
        # =================================================================
        for enemy in self.enemies[:]:
            if self.player.get_rect().colliderect(enemy.get_rect()):
                # Damage player
                self.player.health -= COLLISION_DAMAGE
                
                # Create explosion
                self.explosions.append(Explosion(
                    enemy.x + enemy.width // 2,
                    enemy.y + enemy.height // 2
                ))
                
                # Remove enemy
                self.enemies.remove(enemy)
                
                # Check game over
                if self.player.health <= 0:
                    self.game_over = True

        # =================================================================
        # ENEMY ESCAPE (reached bottom)
        # =================================================================
        for enemy in self.enemies[:]:
            if enemy.y > SCREEN_HEIGHT:
                # Damage player for letting enemy escape
                self.player.health -= ESCAPE_DAMAGE
                self.enemies.remove(enemy)
                
                # Check game over
                if self.player.health <= 0:
                    self.game_over = True

    def draw_hud(self, surface):
        """
        Draw the Heads-Up Display (HUD).
        
        Args:
            surface: Pygame surface to draw on
        
        Displays:
        - Score (top-left)
        - Level (below score)
        - Health (top-right, color-coded)
        """
        # Score display
        score_text = FONT_SMALL.render(f"Score: {self.score}", True, WHITE)
        surface.blit(score_text, (10, 10))
        
        # Level display
        level_text = FONT_SMALL.render(f"Level: {self.level}", True, WHITE)
        surface.blit(level_text, (10, 50))
        
        # Health display with color coding
        # Green if > 50%, Yellow if > 25%, Red if <= 25%
        if self.player.health > 50:
            health_color = GREEN
        elif self.player.health > 25:
            health_color = YELLOW
        else:
            health_color = RED
            
        health_text = FONT_SMALL.render(
            f"Health: {self.player.health}",
            True,
            health_color
        )
        surface.blit(health_text, (SCREEN_WIDTH - 150, 10))

    def draw_game_over(self, surface):
        """
        Draw the game over screen overlay.
        
        Args:
            surface: Pygame surface to draw on
        
        Shows:
        - Semi-transparent dark overlay
        - "GAME OVER" text
        - Final score
        - Restart/Quit instructions
        """
        # Create semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill(BLACK)
        overlay.set_alpha(180)  # 70% opacity
        surface.blit(overlay, (0, 0))
        
        # "GAME OVER" text
        game_over_text = FONT_LARGE.render("GAME OVER", True, RED)
        text_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        surface.blit(game_over_text, text_rect)
        
        # Final score
        score_text = FONT_SMALL.render(f"Final Score: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        surface.blit(score_text, score_rect)
        
        # Instructions
        restart_text = FONT_SMALL.render("Press R to Restart or Q to Quit", True, WHITE)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 70))
        surface.blit(restart_text, restart_rect)

    def reset(self):
        """
        Reset the game to initial state.
        
        Called when player presses R after game over.
        Simply re-initializes the Game object.
        """
        controller = getattr(self, "controller", None)
        self.__init__(controller=controller)

    def _apply_command(self, command: "ControlCommand") -> None:
        """Move and shoot based on the provided control command."""
        dx = 0
        dy = 0
        if command.move_left and not command.move_right:
            dx -= self.player.speed
        elif command.move_right and not command.move_left:
            dx += self.player.speed
        if command.move_up and not command.move_down:
            dy -= self.player.speed
        elif command.move_down and not command.move_up:
            dy += self.player.speed

        self.player.x += dx
        self.player.y += dy

        # Clamp to allowed play area (mirror of Player.move)
        self.player.x = max(0, min(self.player.x, SCREEN_WIDTH - self.player.width))
        self.player.y = max(
            SCREEN_HEIGHT // 2,
            min(self.player.y, SCREEN_HEIGHT - self.player.height - 20)
        )

        if command.shoot:
            self.player.shoot(self.bullets)

    def run(self, screen):
        """
        Main game loop.
        
        Args:
            screen: Pygame display surface
        
        Handles:
        1. Event processing (quit, keyboard)
        2. Game logic updates (movement, spawning, collisions)
        3. Rendering (draw all objects)
        
        Returns:
            bool: False when game should close, True to continue
        """
        clock = pygame.time.Clock()
        running = True
        
        while running:
            # =============================================================
            # EVENT HANDLING
            # =============================================================
            for event in pygame.event.get():
                # Window close button
                if event.type == pygame.QUIT:
                    running = False
                
                # Key press events
                if event.type == pygame.KEYDOWN:
                    # ESC toggles pause
                    if event.key == pygame.K_ESCAPE:
                        self.paused = not self.paused
                    
                    # Game over controls
                    if self.game_over:
                        if event.key == pygame.K_r:
                            self.reset()
                        if event.key == pygame.K_q:
                            running = False

            # =============================================================
            # GAME LOGIC UPDATE (only if not paused/game over)
            # =============================================================
            if not self.game_over and not self.paused:
                if self.controller:
                    command = self.controller.get_command()
                    self._apply_command(command)
                else:
                    # Get current keyboard state
                    keys = pygame.key.get_pressed()

                    # Player movement
                    self.player.move(keys)

                    # Shooting (hold space to fire)
                    if keys[pygame.K_SPACE]:
                        self.player.shoot(self.bullets)
                
                # Spawn enemies
                self.spawn_enemy()
                
                # Move bullets (remove off-screen ones)
                for bullet in self.bullets[:]:
                    bullet.move()
                    if bullet.y < -bullet.height:
                        self.bullets.remove(bullet)
                
                # Move enemies
                for enemy in self.enemies:
                    enemy.move()
                
                # Move background stars
                for star in self.stars:
                    star.move()
                
                # Update explosions (remove finished ones)
                for explosion in self.explosions[:]:
                    explosion.update()
                    if not explosion.active:
                        self.explosions.remove(explosion)
                
                # Check collisions
                self.check_collisions()

            # =============================================================
            # RENDERING
            # =============================================================
            # Clear screen
            screen.fill(BLACK)
            
            # Draw background stars
            for star in self.stars:
                star.draw(screen)
            
            # Draw bullets
            for bullet in self.bullets:
                bullet.draw(screen)
            
            # Draw enemies
            for enemy in self.enemies:
                enemy.draw(screen)
            
            # Draw player
            self.player.draw(screen)
            
            # Draw explosions
            for explosion in self.explosions:
                explosion.draw(screen)
            
            # Draw HUD
            self.draw_hud(screen)
            
            # Draw game over screen
            if self.game_over:
                self.draw_game_over(screen)
            
            # Draw pause overlay
            if self.paused:
                pause_text = FONT_LARGE.render("PAUSED", True, WHITE)
                text_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
                screen.blit(pause_text, text_rect)

            # Update display
            pygame.display.flip()
            
            # Maintain frame rate
            clock.tick(FPS)

        return False  # Signal to close game
