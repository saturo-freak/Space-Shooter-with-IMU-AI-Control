"""
Player Module - player.py
=========================
This module contains the Player class that represents the player's spaceship.

HOW TO USE:
-----------
Import the Player class into your game module:
    from src.entities.player import Player

Create a player instance:
    player = Player()

In your game loop:
    # Handle movement based on keyboard input
    keys = pygame.key.get_pressed()
    player.move(keys)
    
    # Handle shooting (pass the bullets list to add new bullets)
    if keys[pygame.K_SPACE]:
        player.shoot(bullets_list)
    
    # Draw the player on screen
    player.draw(screen)
    
    # Check collisions using the rect
    if player.get_rect().colliderect(enemy.get_rect()):
        player.health -= damage

DEPENDENCIES:
-------------
- pygame: For drawing and input handling
- settings: For configuration constants
- bullet: For creating Bullet objects when shooting
"""

import pygame
from src.config.settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT,
    PLAYER_WIDTH, PLAYER_HEIGHT, PLAYER_SPEED,
    PLAYER_HEALTH, PLAYER_SHOOT_DELAY,
    BLUE, WHITE, RED, GREEN
)
from src.entities.bullet import Bullet


class Player:
    """
    Represents the player's spaceship.
    
    Attributes:
        x, y (int): Position coordinates (top-left corner)
        width, height (int): Dimensions of the spaceship
        speed (int): Movement speed in pixels per frame
        health (int): Current health points
        max_health (int): Maximum health for health bar calculation
        shoot_delay (int): Milliseconds between allowed shots
        last_shot (int): Timestamp of last shot fired
    """
    
    def __init__(self):
        """Initialize player at bottom-center of screen with full health."""
        self.width = PLAYER_WIDTH
        self.height = PLAYER_HEIGHT
        # Center horizontally, position near bottom
        self.x = SCREEN_WIDTH // 2 - self.width // 2
        self.y = SCREEN_HEIGHT - self.height - 20
        self.speed = PLAYER_SPEED
        self.health = PLAYER_HEALTH
        self.max_health = PLAYER_HEALTH
        self.shoot_delay = PLAYER_SHOOT_DELAY
        self.last_shot = 0  # Tracks when last bullet was fired

    def draw(self, surface):
        """
        Draw the player spaceship on the given surface.
        
        Args:
            surface: Pygame surface to draw on (usually the screen)
        
        The spaceship is drawn as:
        - A blue triangle (the ship body)
        - A white circle (the cockpit)
        - A health bar below the ship
        """
        # Draw spaceship body as a triangle pointing upward
        points = [
            (self.x + self.width // 2, self.y),           # Top point (nose)
            (self.x, self.y + self.height),               # Bottom left
            (self.x + self.width, self.y + self.height)   # Bottom right
        ]
        pygame.draw.polygon(surface, BLUE, points)
        
        # Draw cockpit as a white circle in the center
        pygame.draw.circle(
            surface, WHITE,
            (self.x + self.width // 2, self.y + self.height // 2),
            8  # Cockpit radius
        )
        
        # Draw health bar below the ship
        health_width = 50
        health_height = 8
        health_x = self.x
        health_y = self.y + self.height + 5
        
        # Background bar (red - shows damage)
        pygame.draw.rect(surface, RED, (health_x, health_y, health_width, health_height))
        
        # Current health bar (green - shows remaining health)
        current_health_width = (self.health / self.max_health) * health_width
        pygame.draw.rect(surface, GREEN, (health_x, health_y, current_health_width, health_height))

    def move(self, keys):
        """
        Move the player based on keyboard input.
        
        Args:
            keys: Result of pygame.key.get_pressed()
        
        Supports both Arrow keys and WASD for movement.
        Player is constrained to the lower half of the screen.
        """
        # Horizontal movement
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.x += self.speed
        
        # Vertical movement
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.y -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.y += self.speed

        # Keep player within screen bounds
        # Horizontal: 0 to screen width minus player width
        self.x = max(0, min(self.x, SCREEN_WIDTH - self.width))
        # Vertical: restricted to bottom half of screen
        self.y = max(SCREEN_HEIGHT // 2, min(self.y, SCREEN_HEIGHT - self.height - 20))

    def shoot(self, bullets):
        """
        Fire a bullet if enough time has passed since last shot.
        
        Args:
            bullets (list): List to append new Bullet objects to
        
        Uses shoot_delay to limit fire rate (prevents bullet spam).
        """
        current_time = pygame.time.get_ticks()
        if current_time - self.last_shot > self.shoot_delay:
            # Create bullet at top-center of player ship
            bullet = Bullet(self.x + self.width // 2 - 3, self.y)
            bullets.append(bullet)
            self.last_shot = current_time

    def get_rect(self):
        """
        Get the collision rectangle for the player.
        
        Returns:
            pygame.Rect: Rectangle representing player's hitbox
        
        Used for collision detection with enemies.
        """
        return pygame.Rect(self.x, self.y, self.width, self.height)
