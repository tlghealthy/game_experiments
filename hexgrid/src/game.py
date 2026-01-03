"""Game state management and logic."""

from typing import Dict, List, Optional, Tuple
from src.piece import Piece
from src.hex_grid import get_neighbors, hex_distance
import config

HexCoord = Tuple[int, int]


class Game:
    """Manages the game state and turn-based logic."""

    def __init__(self):
        """Initialize the game with pieces in starting positions."""
        self.board: Dict[HexCoord, Piece] = {}
        self.current_player = config.PLAYER_1
        self.selected_piece: Optional[HexCoord] = None
        self.valid_moves: List[HexCoord] = []

        # Initialize pieces
        self._setup_pieces()

    def _setup_pieces(self):
        """Place initial pieces on the board."""
        # Place Player 1 pieces
        for pos in config.PLAYER_1_START:
            self.board[pos] = Piece(config.PLAYER_1, pos)

        # Place Player 2 pieces
        for pos in config.PLAYER_2_START:
            self.board[pos] = Piece(config.PLAYER_2, pos)

    def select_piece(self, hex_coord: HexCoord) -> bool:
        """Select a piece at the given hex coordinate.

        Args:
            hex_coord: Hex coordinate to select

        Returns:
            True if a piece was selected, False otherwise
        """
        # Check if there's a piece at this position
        if hex_coord not in self.board:
            return False

        piece = self.board[hex_coord]

        # Check if the piece belongs to the current player
        if piece.owner != self.current_player:
            return False

        # Select the piece
        self.selected_piece = hex_coord
        self.valid_moves = self._calculate_valid_moves(hex_coord)
        return True

    def _calculate_valid_moves(self, hex_coord: HexCoord) -> List[HexCoord]:
        """Calculate valid move destinations for a piece.

        Args:
            hex_coord: Position of the piece

        Returns:
            List of valid destination coordinates
        """
        # Get all adjacent hexagons
        neighbors = get_neighbors(hex_coord, config.GRID_WIDTH, config.GRID_HEIGHT)

        # Filter out occupied hexagons
        valid = [n for n in neighbors if n not in self.board]

        return valid

    def move_piece(self, destination: HexCoord) -> bool:
        """Move the selected piece to a destination.

        Args:
            destination: Target hex coordinate

        Returns:
            True if the move was successful, False otherwise
        """
        # Check if a piece is selected
        if self.selected_piece is None:
            return False

        # Check if the destination is valid
        if destination not in self.valid_moves:
            return False

        # Move the piece
        piece = self.board[self.selected_piece]
        del self.board[self.selected_piece]
        piece.move(destination)
        self.board[destination] = piece

        # Clear selection
        self.selected_piece = None
        self.valid_moves = []

        # Switch turns
        self._switch_turn()

        return True

    def handle_click(self, hex_coord: HexCoord) -> bool:
        """Handle a click on a hex coordinate.

        Args:
            hex_coord: Clicked hex coordinate

        Returns:
            True if the click resulted in an action, False otherwise
        """
        # If a piece is selected, try to move it
        if self.selected_piece is not None:
            if hex_coord in self.valid_moves:
                return self.move_piece(hex_coord)
            # If clicking on another piece owned by current player, select it instead
            elif hex_coord in self.board and self.board[hex_coord].owner == self.current_player:
                return self.select_piece(hex_coord)
            else:
                # Deselect if clicking on invalid location
                self.selected_piece = None
                self.valid_moves = []
                return False
        else:
            # No piece selected, try to select one
            return self.select_piece(hex_coord)

    def _switch_turn(self):
        """Switch to the other player's turn."""
        if self.current_player == config.PLAYER_1:
            self.current_player = config.PLAYER_2
        else:
            self.current_player = config.PLAYER_1

    def get_piece_at(self, hex_coord: HexCoord) -> Optional[Piece]:
        """Get the piece at a hex coordinate.

        Args:
            hex_coord: Hex coordinate to check

        Returns:
            Piece at the coordinate, or None if empty
        """
        return self.board.get(hex_coord)

    def is_piece_selected(self, hex_coord: HexCoord) -> bool:
        """Check if a piece at the given coordinate is selected.

        Args:
            hex_coord: Hex coordinate to check

        Returns:
            True if the piece is selected, False otherwise
        """
        return self.selected_piece == hex_coord

    def is_valid_move(self, hex_coord: HexCoord) -> bool:
        """Check if a hex coordinate is a valid move destination.

        Args:
            hex_coord: Hex coordinate to check

        Returns:
            True if it's a valid move, False otherwise
        """
        return hex_coord in self.valid_moves
