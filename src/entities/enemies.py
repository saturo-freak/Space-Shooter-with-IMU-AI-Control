"""
Enemies Module - enemies.py
===========================
This module contains enemy classes that the player must shoot down.

HOW TO USE:
-----------
Import enemy classes:
    from src.entities.enemies import Enemy, StrongEnemy

Spawn enemies (usually on a timer):
    if should_spawn:
        if random.random() < 0.3:  # 30% chance for strong enemy
            enemies.append(StrongEnemy())
        else:
            enemies.append(Enemy())

In your game loop:
    # Move all enemies
    for enemy in enemies:
        enemy.move()
    
    # Draw all enemies
    for enemy in enemies:
        enemy.draw(screen)
    
    # Check if enemy escaped (reached bottom)
    for enemy in enemies[:]:
        if enemy.y > SCREEN_HEIGHT:
            enemies.remove(enemy)
            player.health -= ESCAPE_DAMAGE
    
    # Check bullet collision
    if bullet.get_rect().colliderect(enemy.get_rect()):
        enemy.health -= 1
        if enemy.health <= 0:
            score += enemy.points
            enemies.remove(enemy)

ENEMY TYPES:
------------
1. Enemy (Regular):
   - Small, fast, weak (1 hit to kill)
   - Worth 10 points
   
2. StrongEnemy:
   - Larger, slower, tougher (3 hits to kill)
   - Worth 30 points

DEPENDENCIES:
-------------
- pygame: For drawing
- random: For random spawn positions and speeds
- settings: For enemy configuration
"""

import pygame
import random
from src.config.settings import (
    SCREEN_WIDTH,
    ENEMY_WIDTH, ENEMY_HEIGHT, ENEMY_SPEED_MIN, ENEMY_SPEED_MAX,
    ENEMY_HEALTH, ENEMY_POINTS,
    STRONG_ENEMY_WIDTH, STRONG_ENEMY_HEIGHT,
    STRONG_ENEMY_SPEED_MIN, STRONG_ENEMY_SPEED_MAX,
    STRONG_ENEMY_HEALTH, STRONG_ENEMY_POINTS,
    RED, ORANGE
)


class Enemy:
    """
    Regular enemy ship that falls from the top of the screen.
    
    Spawns at random x position above the visible screen,
    falls at a random speed. Takes 1 hit to destroy.
    
    Attributes:
        x, y (int): Position (top-left corner)
        width, height (int): Dimensions
        speed (float): Downward movement speed
        health (int): Hits remaining before destruction
        points (int): Score awarded when destroyed
    """
    
    def __init__(self):
        """
        Initialize enemy at random position above screen.
        
        Y position is negative so enemy "enters" from top.
        """
        self.width = ENEMY_WIDTH
        self.height = ENEMY_HEIGHT
        # Random x position within screen bounds
        self.x = random.randint(0, SCREEN_WIDTH - self.width)
        # Spawn above visible area (-100 to -40 pixels)
        self.y = random.randint(-100, -40)
        # Random speed for variety
        self.speed = random.uniform(ENEMY_SPEED_MIN, ENEMY_SPEED_MAX)
        self.health = ENEMY_HEALTH
        self.points = ENEMY_POINTS

    def draw(self, surface):
        """
        Draw the enemy ship (inverted triangle pointing down).
        
        Args:
            surface: Pygame surface to draw on
        
        Enemy is red with an orange cockpit, facing downward
        (opposite of player ship).
        """
        # Inverted triangle (pointing down toward player)
        points = [
            (self.x + self.width // 2, self.y + self.height),  # Bottom point
            (self.x, self.y),                                   # Top left
            (self.x + self.width, self.y)                       # Top right
        ]
        pygame.draw.polygon(surface, RED, points)
        
        # Orange cockpit
        pygame.draw.circle(
            surface, ORANGE,
            (self.x + self.width // 2, self.y + self.height // 3),
            6  # Cockpit radius
        )

    def move(self):
        """
        Move the enemy downward.
        
        Called once per frame. Increases y to move toward bottom.
        """
        self.y += self.speed

    def get_rect(self):
        """
        Get the collision rectangle for the enemy.
        
        Returns:
            pygame.Rect: Rectangle for collision detection
        """
        return pygame.Rect(self.x, self.y, self.width, self.height)


class StrongEnemy(Enemy):
    """
    Stronger enemy variant - larger, slower, more health.
    
    Inherits from Enemy but overrides size, speed, and health.
    Worth more points when destroyed.
    
    This demonstrates class inheritance:
    - Inherits draw() and move() logic but with different values
    - draw() is overridden to create a different visual appearance
    """
    
    def __init__(self):
        """
        Initialize strong enemy with enhanced stats.
        
        Calls parent __init__ first, then overrides values.
        """
        super().__init__()  # Call parent constructor
        
        # Override with stronger stats
        self.width = STRONG_ENEMY_WIDTH
        self.height = STRONG_ENEMY_HEIGHT
        # Recalculate x to fit new width
        self.x = random.randint(0, SCREEN_WIDTH - self.width)
        # Slower but more menacing
        self.speed = random.uniform(STRONG_ENEMY_SPEED_MIN, STRONG_ENEMY_SPEED_MAX)
        self.health = STRONG_ENEMY_HEALTH
        self.points = STRONG_ENEMY_POINTS

    def draw(self, surface):
        """
        Draw the strong enemy with a more intimidating design.
        
        Args:
            surface: Pygame surface to draw on
        
        Uses a pentagon shape and darker red color to
        distinguish from regular enemies.
        """
        # Pentagon shape for more menacing look
        points = [
            (self.x + self.width // 2, self.y + self.height),  # Bottom point
            (self.x, self.y + 10),                              # Left side
            (self.x + 10, self.y),                              # Top left
            (self.x + self.width - 10, self.y),                 # Top right
            (self.x + self.width, self.y + 10)                  # Right side
        ]
        # Darker red for strong enemies
        pygame.draw.polygon(surface, (150, 0, 0), points)
        
        # Larger red cockpit
        pygame.draw.circle(
            surface, RED,
            (self.x + self.width // 2, self.y + self.height // 3),
            10  # Larger cockpit
        )
