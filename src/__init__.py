"""
Space Shooter Game Package
==========================
A modular space shooting game built with Pygame.

Package Structure:
------------------
src/
├── __init__.py      # This file - package initialization
├── config/          # Configuration module
│   └── settings.py  # Game constants and settings
├── entities/        # Game objects
│   ├── player.py    # Player spaceship
│   ├── bullet.py    # Player projectiles
│   └── enemies.py   # Enemy ships
├── effects/         # Visual effects
│   └── effects.py   # Stars, explosions
└── core/            # Core game logic
    └── game.py      # Main game class

Usage:
------
    from src.core.game import Game
    from src.config.settings import SCREEN_WIDTH, SCREEN_HEIGHT
"""
