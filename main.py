"""
Main Entry Point - main.py
==========================
This is the main entry point for the Space Shooter game.

HOW TO RUN:
-----------
    python main.py

Or with the UV environment:
    source .venv/bin/activate
    python main.py

If you have OpenGL driver issues:
    LD_PRELOAD=/usr/lib/x86_64-linux-gnu/libstdc++.so.6 \
    LIBGL_DRIVERS_PATH=/usr/lib/x86_64-linux-gnu/dri \
    python main.py

AI CONTROL MODE:
----------------
Enable IMU-driven autopilot (requires trained model + serial stream):
    python main.py --ai --model-path models/imu_controller.joblib --serial-port /dev/ttyUSB0

Disable keyboard fallback when AI is active:
    python main.py --ai --no-keyboard

PROJECT STRUCTURE:
------------------
game/
├── main.py                  <- This file (entry point)
├── src/                     <- Source code package
│   ├── __init__.py          <- Package initialization
│   ├── config/              <- Configuration module
│   │   ├── __init__.py
│   │   └── settings.py      <- Game constants and settings
│   ├── entities/            <- Game objects
│   │   ├── __init__.py
│   │   ├── player.py        <- Player spaceship
│   │   ├── bullet.py        <- Player projectiles
│   │   └── enemies.py       <- Enemy ships
│   ├── effects/             <- Visual effects
│   │   ├── __init__.py
│   │   └── effects.py       <- Stars, explosions
│   └── core/                <- Core game logic
│       ├── __init__.py
│       └── game.py          <- Main game class
├── ai_pipeline/             <- AI control pipeline
│   ├── __init__.py
│   ├── data_acquisition.py  <- ESP32 + MPU6050 streaming
│   ├── data_analysis.py     <- Feature engineering helpers
│   ├── model.py             <- Classifier training / inference
│   ├── controller.py        <- Runtime AI driver
│   └── deployment.py        <- Model export & serving utilities
└── .venv/                   <- UV virtual environment

MODULE RELATIONSHIPS:
---------------------
main.py
    └── imports: pygame, src.config.settings, src.core.game, ai_pipeline.*
    
src/core/game.py (Game class)
    └── imports: src.config.settings, src.entities.*, src.effects.*
    
src/entities/player.py (Player class)
    └── imports: src.config.settings, src.entities.bullet
    
src/entities/bullet.py (Bullet class)
    └── imports: src.config.settings
    
src/entities/enemies.py (Enemy, StrongEnemy classes)
    └── imports: src.config.settings
    
src/effects/effects.py (Star, Explosion classes)
    └── imports: src.config.settings

src/config/settings.py
    └── imports: pygame (for fonts)
    └── No dependencies on other game modules
    
ai_pipeline.controller (AIController)
    └── imports: ai_pipeline.data_acquisition, ai_pipeline.model

ai_pipeline.model (IMUClassifier)
    └── imports: ai_pipeline.data_analysis

ai_pipeline.data_analysis
    └── imports: ai_pipeline.data_acquisition

ai_pipeline.data_acquisition
    └── No game-code dependencies


GAME CONTROLS:
--------------
- Arrow Keys / WASD : Move spaceship
- SPACE             : Shoot
- ESC               : Pause / Resume
- R                 : Restart (when game over)
- Q                 : Quit (when game over)

GAME MECHANICS:
---------------
1. Player starts with 100 health
2. Enemies fall from top of screen
3. Shoot enemies to earn points
4. Regular enemy: 1 hit, 10 points
5. Strong enemy: 3 hits, 30 points
6. Collision with enemy: -20 health
7. Enemy escapes: -10 health
8. Level increases every 100 points
9. Higher levels = more enemies, more strong enemies
"""

import argparse
import logging
from pathlib import Path
from typing import Optional

import pygame
from src.config.settings import SCREEN_WIDTH, SCREEN_HEIGHT
from src.core.game import Game
from ai_pipeline.controller import AIController
from ai_pipeline.data_acquisition import IMUDataCollector


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments for runtime configuration."""
    parser = argparse.ArgumentParser(description="Space Shooter with optional IMU AI control")
    parser.add_argument("--ai", action="store_true", help="Enable AI controller driven by IMU data")
    parser.add_argument("--model-path", type=Path, default=Path("models/imu_controller.joblib"), help="Path to trained IMU model")
    parser.add_argument("--serial-port", type=str, help="Serial port exposing ESP32 telemetry (e.g., /dev/ttyUSB0)")
    parser.add_argument("--baud-rate", type=int, default=115200, help="Baud rate for the ESP32 serial connection")
    parser.add_argument("--no-keyboard", action="store_true", help="Disable keyboard fallback when AI mode is active")
    parser.add_argument("--log-level", default="INFO", help="Logging level (DEBUG, INFO, WARNING, ERROR)")
    return parser.parse_args()


def main() -> None:
    """
    Initialize Pygame and run the game.
    
    Steps:
    1. Initialize Pygame
    2. Create game window
    3. Create Game instance
    4. Run game loop
    5. Cleanup on exit
    """
    args = parse_args()
    logging.basicConfig(level=getattr(logging, args.log_level.upper(), logging.INFO))

    # Initialize all pygame modules
    pygame.init()

    # Create the game window
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Space Shooter")

    controller: Optional[AIController] = None
    collector: Optional[IMUDataCollector] = None

    if args.ai:
        controller = AIController()
        try:
            if args.model_path:
                controller.load_model(str(args.model_path))
        except FileNotFoundError:
            logging.error("Model file not found at %s", args.model_path)
            pygame.quit()
            return

        if args.serial_port:
            collector = IMUDataCollector(args.serial_port, baud_rate=args.baud_rate)
            try:
                collector.connect()
                controller.attach_collector(collector)
            except RuntimeError as error:
                logging.error("Failed to connect to IMU stream: %s", error)
                pygame.quit()
                return
        controller.enable_keyboard_fallback(not args.no_keyboard)

    # Create and run the game
    game = Game(controller=controller)
    try:
        game.run(screen)
    finally:
        if collector:
            collector.disconnect()
        pygame.quit()


# Entry point - only runs if this file is executed directly
if __name__ == "__main__":
    main()
