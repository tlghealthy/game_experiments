"""Input handling for mouse clicks."""

import pygame
from typing import Optional, Tuple
from src.game import Game
from src.renderer import Renderer
import config

HexCoord = Tuple[int, int]


class InputHandler:
    """Handles user input events."""

    def __init__(self, game: Game, renderer: Renderer):
        """Initialize the input handler.

        Args:
            game: Game instance
            renderer: Renderer instance (for coordinate conversion)
        """
        self.game = game
        self.renderer = renderer

    def handle_events(self) -> bool:
        """Process all pygame events.

        Returns:
            False if the game should quit, True otherwise
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    self._handle_click(event.pos)

        return True

    def _handle_click(self, pixel_pos: Tuple[int, int]):
        """Handle a mouse click.

        Args:
            pixel_pos: Pixel position (x, y) of the click
        """
        # Convert pixel to hex coordinate
        hex_coord = self.renderer.pixel_to_hex(pixel_pos)

        # Check if the hex is valid
        if not self._is_valid_coordinate(hex_coord):
            return

        # Let the game handle the click
        self.game.handle_click(hex_coord)

    def _is_valid_coordinate(self, hex_coord: HexCoord) -> bool:
        """Check if a hex coordinate is within the grid.

        Args:
            hex_coord: Hex coordinate (q, r)

        Returns:
            True if valid, False otherwise
        """
        q, r = hex_coord
        return 0 <= q < config.GRID_WIDTH and 0 <= r < config.GRID_HEIGHT
