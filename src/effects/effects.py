"""
Effects Module - effects.py
===========================
This module contains visual effect classes (stars, explosions).

HOW TO USE:
-----------
Import effect classes:
    from src.effects.effects import Star, Explosion

STARS (Background):
-------------------
Create stars once at game start:
    stars = [Star() for _ in range(50)]  # 50 background stars

In your game loop:
    # Move and draw stars (creates parallax scrolling effect)
    for star in stars:
        star.move()
        star.draw(screen)

EXPLOSIONS (When enemies die):
------------------------------
Create explosion when enemy is destroyed:
    explosion = Explosion(enemy.x + enemy.width // 2, enemy.y + enemy.height // 2)
    explosions.append(explosion)

In your game loop:
    # Update and draw explosions
    for explosion in explosions[:]:  # [:] for safe removal
        explosion.update()
        explosion.draw(screen)
        
        # Remove finished explosions
        if not explosion.active:
            explosions.remove(explosion)

DEPENDENCIES:
-------------
- pygame: For drawing
- random: For random star positions and speeds
- settings: For screen dimensions and colors
"""

import pygame
import random
from src.config.settings import SCREEN_WIDTH, SCREEN_HEIGHT, WHITE


class Star:
    """
    Background star for parallax scrolling effect.
    
    Stars move downward at different speeds, creating an
    illusion of movement through space. When a star goes
    off-screen, it reappears at the top.
    
    Attributes:
        x, y (int): Position on screen
        speed (float): Downward movement speed (1-3 pixels/frame)
        size (int): Star radius in pixels (1-3)
    """
    
    def __init__(self):
        """
        Initialize star at random position with random properties.
        
        Smaller, slower stars appear farther away (parallax effect).
        """
        self.x = random.randint(0, SCREEN_WIDTH)
        self.y = random.randint(0, SCREEN_HEIGHT)
        # Random speed creates depth illusion
        self.speed = random.uniform(1, 3)
        # Random size (1-3 pixels)
        self.size = random.randint(1, 3)

    def move(self):
        """
        Move the star downward, wrap around at bottom.
        
        When star goes below screen, it reappears at top
        with a new random x position.
        """
        self.y += self.speed
        
        # Wrap around to top when off screen
        if self.y > SCREEN_HEIGHT:
            self.y = 0
            self.x = random.randint(0, SCREEN_WIDTH)

    def draw(self, surface):
        """
        Draw the star as a white circle.
        
        Args:
            surface: Pygame surface to draw on
        """
        pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), self.size)


class Explosion:
    """
    Animated explosion effect when enemies are destroyed.
    
    Creates expanding circles that fade out over time.
    The explosion is "active" until it reaches max size
    or becomes fully transparent.
    
    Attributes:
        x, y (int): Center position of explosion
        radius (int): Current radius (grows over time)
        max_radius (int): Maximum size before deactivating
        growth_rate (int): How fast the explosion expands
        alpha (int): Transparency (255=opaque, 0=invisible)
        active (bool): Whether explosion should still be drawn
    """
    
    def __init__(self, x, y):
        """
        Create an explosion at the specified position.
        
        Args:
            x (int): X coordinate of explosion center
            y (int): Y coordinate of explosion center
        
        Typically called with enemy's center position.
        """
        self.x = x
        self.y = y
        self.radius = 5          # Start small
        self.max_radius = 30     # Grow to this size
        self.growth_rate = 3     # Pixels per frame
        self.alpha = 255         # Start fully visible
        self.active = True       # Flag for removal

    def update(self):
        """
        Update explosion animation state.
        
        Increases radius and decreases alpha (fade out).
        Deactivates when either max size or full transparency reached.
        """
        self.radius += self.growth_rate
        self.alpha -= 15  # Fade out gradually
        
        # Deactivate when animation complete
        if self.radius >= self.max_radius or self.alpha <= 0:
            self.active = False

    def draw(self, surface):
        """
        Draw the explosion effect.
        
        Args:
            surface: Pygame surface to draw on
        
        Draws multiple concentric circles with decreasing
        brightness to create a fire/explosion effect.
        
        Note: Uses simple circles instead of alpha blending
        for better performance.
        """
        if self.active:
            # Draw 3 concentric circles for fire effect
            for i in range(3):
                # Each circle is smaller and dimmer
                radius = max(1, self.radius - i * 5)
                # Color goes from yellow to orange to red
                color = (255, max(0, 200 - i * 70), 0)
                # Draw as outline (width=2) for better effect
                pygame.draw.circle(surface, color, (int(self.x), int(self.y)), radius, 2)
