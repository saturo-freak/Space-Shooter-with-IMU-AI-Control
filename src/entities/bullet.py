"""
Bullet Module - bullet.py
=========================
This module contains the Bullet class for player projectiles.

HOW TO USE:
-----------
Import the Bullet class:
    from src.entities.bullet import Bullet

Create bullets when player shoots:
    bullet = Bullet(x_position, y_position)
    bullets_list.append(bullet)

In your game loop:
    # Move all bullets
    for bullet in bullets[:]:  # Use [:] to safely remove during iteration
        bullet.move()
        
        # Remove bullets that go off screen
        if bullet.y < -bullet.height:
            bullets.remove(bullet)
    
    # Draw all bullets
    for bullet in bullets:
        bullet.draw(screen)
    
    # Check collision with enemies
    if bullet.get_rect().colliderect(enemy.get_rect()):
        # Handle hit

DEPENDENCIES:
-------------
- pygame: For drawing rectangles
- settings: For bullet configuration (size, speed, colors)
"""

import pygame
from src.config.settings import (
    BULLET_WIDTH, BULLET_HEIGHT, BULLET_SPEED,
    YELLOW, ORANGE
)


class Bullet:
    """
    Represents a projectile fired by the player.
    
    Bullets travel upward from where they were created.
    They should be removed when they leave the screen (y < 0).
    
    Attributes:
        x, y (int): Position coordinates (top-left corner)
        width, height (int): Dimensions of the bullet
        speed (int): Upward movement speed (pixels per frame)
    """
    
    def __init__(self, x, y):
        """
        Create a bullet at the specified position.
        
        Args:
            x (int): X coordinate (usually player's center)
            y (int): Y coordinate (usually player's top edge)
        """
        self.x = x
        self.y = y
        self.width = BULLET_WIDTH
        self.height = BULLET_HEIGHT
        self.speed = BULLET_SPEED

    def draw(self, surface):
        """
        Draw the bullet with a glow effect.
        
        Args:
            surface: Pygame surface to draw on
        
        Draws a yellow rectangle with an orange inner glow
        to create a visual "laser" effect.
        """
        # Outer yellow rectangle
        pygame.draw.rect(surface, YELLOW, (self.x, self.y, self.width, self.height))
        
        # Inner orange glow (slightly smaller for effect)
        pygame.draw.rect(surface, ORANGE, (self.x + 1, self.y, self.width - 2, self.height))

    def move(self):
        """
        Move the bullet upward.
        
        Called once per frame. Decreases y to move toward top of screen.
        """
        self.y -= self.speed

    def get_rect(self):
        """
        Get the collision rectangle for the bullet.
        
        Returns:
            pygame.Rect: Rectangle for collision detection
        
        Used to check if bullet hits an enemy.
        """
        return pygame.Rect(self.x, self.y, self.width, self.height)
