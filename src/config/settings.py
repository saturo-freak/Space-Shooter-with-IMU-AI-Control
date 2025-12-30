"""
Settings Module - settings.py
=============================
This module contains all game configuration constants and settings.

HOW TO USE:
-----------
Import specific constants or all settings into other modules:
    from src.config.settings import SCREEN_WIDTH, SCREEN_HEIGHT, WHITE, BLACK
    # or
    from src.config import *

This centralizes all game configuration in one place, making it easy to:
- Adjust game difficulty (speeds, spawn rates)
- Change visual settings (colors, dimensions)
- Modify game behavior without touching game logic
"""

import pygame

# Initialize Pygame (required for font initialization)
pygame.init()

# =============================================================================
# SCREEN CONFIGURATION
# =============================================================================
# These define the game window dimensions
SCREEN_WIDTH = 800   # Width of the game window in pixels
SCREEN_HEIGHT = 600  # Height of the game window in pixels

# =============================================================================
# FRAME RATE
# =============================================================================
# Controls game speed - higher FPS = smoother but more CPU intensive
FPS = 60

# =============================================================================
# COLOR DEFINITIONS (RGB format)
# =============================================================================
# Basic colors used throughout the game
WHITE = (255, 255, 255)   # Used for text and stars
BLACK = (0, 0, 0)         # Used for background
RED = (255, 0, 0)         # Used for enemies and damage indicators
GREEN = (0, 255, 0)       # Used for health bars
BLUE = (0, 100, 255)      # Used for player spaceship
YELLOW = (255, 255, 0)    # Used for bullets
ORANGE = (255, 165, 0)    # Used for bullet glow and explosions

# =============================================================================
# PLAYER SETTINGS
# =============================================================================
PLAYER_WIDTH = 50         # Player ship width in pixels
PLAYER_HEIGHT = 40        # Player ship height in pixels
PLAYER_SPEED = 7          # How fast player moves (pixels per frame)
PLAYER_HEALTH = 100       # Starting health points
PLAYER_SHOOT_DELAY = 250  # Milliseconds between shots (fire rate)

# =============================================================================
# BULLET SETTINGS
# =============================================================================
BULLET_WIDTH = 6          # Bullet width in pixels
BULLET_HEIGHT = 15        # Bullet height in pixels
BULLET_SPEED = 10         # How fast bullets travel upward

# =============================================================================
# ENEMY SETTINGS
# =============================================================================
# Regular enemy settings
ENEMY_WIDTH = 40          # Regular enemy width
ENEMY_HEIGHT = 40         # Regular enemy height
ENEMY_SPEED_MIN = 2       # Minimum fall speed
ENEMY_SPEED_MAX = 5       # Maximum fall speed
ENEMY_HEALTH = 1          # Hits to destroy
ENEMY_POINTS = 10         # Score for destroying

# Strong enemy settings
STRONG_ENEMY_WIDTH = 60   # Strong enemy width
STRONG_ENEMY_HEIGHT = 50  # Strong enemy height
STRONG_ENEMY_SPEED_MIN = 1
STRONG_ENEMY_SPEED_MAX = 3
STRONG_ENEMY_HEALTH = 3   # Takes 3 hits to destroy
STRONG_ENEMY_POINTS = 30  # More points for destroying

# =============================================================================
# SPAWN SETTINGS
# =============================================================================
ENEMY_SPAWN_DELAY = 1500  # Initial delay between enemy spawns (ms)
MIN_SPAWN_DELAY = 500     # Minimum spawn delay (game gets harder)

# =============================================================================
# DAMAGE VALUES
# =============================================================================
COLLISION_DAMAGE = 20     # Damage when enemy hits player
ESCAPE_DAMAGE = 10        # Damage when enemy escapes (reaches bottom)

# =============================================================================
# FONTS
# =============================================================================
# Pre-configured fonts for consistent text rendering
FONT_SMALL = pygame.font.Font(None, 36)   # For HUD text
FONT_LARGE = pygame.font.Font(None, 72)   # For titles (GAME OVER, PAUSED)
