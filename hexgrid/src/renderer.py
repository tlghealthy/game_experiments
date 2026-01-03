"""Pygame rendering functions."""

import pygame
from typing import Tuple
from src.hex_grid import (
    hex_to_pixel_isometric,
    get_hex_corners_isometric,
    pixel_to_hex_isometric
)
from src.game import Game
import config

PixelCoord = Tuple[float, float]


class Renderer:
    """Handles all rendering for the game."""

    def __init__(self, screen: pygame.Surface):
        """Initialize the renderer.

        Args:
            screen: Pygame surface to draw on
        """
        self.screen = screen
        self.font = pygame.font.Font(None, 36)

        # Calculate grid origin to center it on screen
        self.origin = self._calculate_origin()

    def _calculate_origin(self) -> PixelCoord:
        """Calculate the origin point to center the grid on screen.

        Returns:
            Origin point as (x, y) tuple
        """
        # Calculate approximate grid dimensions for isometric view
        # Isometric view compresses the space differently
        grid_width_pixels = config.HEX_SIZE * 3/2 * config.GRID_WIDTH * 0.866
        grid_height_pixels = config.HEX_SIZE * 1.732 * config.GRID_HEIGHT * 0.5

        # Center the grid with adjusted positioning for isometric view
        origin_x = (config.WINDOW_WIDTH - grid_width_pixels) / 2 + config.HEX_SIZE * 2
        origin_y = (config.WINDOW_HEIGHT - grid_height_pixels) / 2 + config.HEX_SIZE * 3

        return (origin_x, origin_y)

    def draw(self, game: Game):
        """Draw the entire game state.

        Args:
            game: Game instance to render
        """
        # Clear screen
        self.screen.fill(config.COLOR_BACKGROUND)

        # Draw grid
        self._draw_grid(game)

        # Draw pieces
        self._draw_pieces(game)

        # Draw UI
        self._draw_ui(game)

        # Update display
        pygame.display.flip()

    def _draw_grid(self, game: Game):
        """Draw the hexagonal grid in isometric view.

        Args:
            game: Game instance
        """
        # Draw from back to front for proper layering in isometric view
        for r in range(config.GRID_HEIGHT - 1, -1, -1):
            for q in range(config.GRID_WIDTH):
                hex_coord = (q, r)
                center = hex_to_pixel_isometric(hex_coord, config.HEX_SIZE, self.origin)
                corners = get_hex_corners_isometric(center, config.HEX_SIZE)

                # Determine fill color based on state
                fill_color = config.COLOR_HEX_FILL

                # Highlight selected piece
                if game.is_piece_selected(hex_coord):
                    fill_color = config.COLOR_HIGHLIGHT

                # Highlight valid moves
                if game.is_valid_move(hex_coord):
                    fill_color = config.COLOR_VALID_MOVE

                # Add subtle depth shading based on position
                depth_factor = (r / config.GRID_HEIGHT) * 0.15
                shaded_color = tuple(max(0, int(c * (1 - depth_factor))) for c in fill_color)

                # Draw filled hexagon
                pygame.draw.polygon(self.screen, shaded_color, corners)

                # Draw outline
                pygame.draw.polygon(self.screen, config.COLOR_HEX_OUTLINE, corners, 2)

    def _draw_pieces(self, game: Game):
        """Draw all pieces on the board in isometric view.

        Args:
            game: Game instance
        """
        # Sort pieces by depth (r coordinate) for proper layering
        sorted_pieces = sorted(game.board.items(), key=lambda x: -x[0][1])

        for hex_coord, piece in sorted_pieces:
            center = hex_to_pixel_isometric(hex_coord, config.HEX_SIZE, self.origin)

            # Choose color based on owner
            if piece.owner == config.PLAYER_1:
                color = config.COLOR_PLAYER_1
            else:
                color = config.COLOR_PLAYER_2

            # Draw shadow for depth effect
            shadow_offset = 3
            pygame.draw.circle(
                self.screen,
                (0, 0, 0, 128),
                (int(center[0] + shadow_offset), int(center[1] + shadow_offset)),
                config.PIECE_RADIUS,
                0
            )

            # Draw piece as a circle
            pygame.draw.circle(
                self.screen,
                color,
                (int(center[0]), int(center[1])),
                config.PIECE_RADIUS
            )

            # Draw highlight on top for 3D effect
            highlight_color = tuple(min(255, c + 50) for c in color)
            pygame.draw.circle(
                self.screen,
                highlight_color,
                (int(center[0] - 3), int(center[1] - 3)),
                config.PIECE_RADIUS // 3
            )

            # Draw outline
            pygame.draw.circle(
                self.screen,
                (255, 255, 255),
                (int(center[0]), int(center[1])),
                config.PIECE_RADIUS,
                2
            )

    def _draw_ui(self, game: Game):
        """Draw UI elements (current player, etc.).

        Args:
            game: Game instance
        """
        # Display current player
        player_text = f"Player {game.current_player}'s Turn"
        text_surface = self.font.render(player_text, True, config.COLOR_TEXT)
        text_rect = text_surface.get_rect(center=(config.WINDOW_WIDTH // 2, 30))
        self.screen.blit(text_surface, text_rect)

        # Draw player indicators
        self._draw_player_indicator(config.PLAYER_1, 50, 30, game.current_player == config.PLAYER_1)
        self._draw_player_indicator(config.PLAYER_2, config.WINDOW_WIDTH - 50, 30, game.current_player == config.PLAYER_2)

    def _draw_player_indicator(self, player: int, x: int, y: int, is_active: bool):
        """Draw a player indicator circle.

        Args:
            player: Player number (1 or 2)
            x: X position
            y: Y position
            is_active: Whether this is the active player
        """
        if player == config.PLAYER_1:
            color = config.COLOR_PLAYER_1
        else:
            color = config.COLOR_PLAYER_2

        radius = 20 if is_active else 15

        pygame.draw.circle(self.screen, color, (x, y), radius)

        if is_active:
            pygame.draw.circle(self.screen, (255, 255, 255), (x, y), radius, 3)

    def pixel_to_hex(self, pixel: PixelCoord):
        """Convert screen pixel to hex coordinate using renderer's origin (isometric).

        Args:
            pixel: Pixel coordinate (x, y)

        Returns:
            Hex coordinate (q, r)
        """
        return pixel_to_hex_isometric(pixel, config.HEX_SIZE, self.origin)
