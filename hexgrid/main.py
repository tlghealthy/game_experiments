"""Hexagonal Grid Game - Main Entry Point"""

import pygame
import sys
from src.game import Game
from src.renderer import Renderer
from src.input_handler import InputHandler
import config


def main():
    """Initialize and run the game."""
    # Initialize pygame
    pygame.init()

    # Create window
    screen = pygame.display.set_mode((config.WINDOW_WIDTH, config.WINDOW_HEIGHT))
    pygame.display.set_caption("Hexagonal Grid Game")

    # Create clock for FPS control
    clock = pygame.time.Clock()

    # Create game components
    game = Game()
    renderer = Renderer(screen)
    input_handler = InputHandler(game, renderer)

    # Main game loop
    running = True
    while running:
        # Handle input
        running = input_handler.handle_events()

        # Render
        renderer.draw(game)

        # Control FPS
        clock.tick(config.FPS)

    # Cleanup
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
