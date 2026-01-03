"""Game piece representation."""

from typing import Tuple

HexCoord = Tuple[int, int]


class Piece:
    """Represents a game piece on the hexagonal grid."""

    def __init__(self, owner: int, position: HexCoord):
        """Initialize a piece.

        Args:
            owner: Player number (1 or 2)
            position: Hex coordinate (q, r) where the piece is located
        """
        self.owner = owner
        self.position = position

    def move(self, new_position: HexCoord):
        """Move the piece to a new position.

        Args:
            new_position: New hex coordinate (q, r)
        """
        self.position = new_position

    def __repr__(self):
        return f"Piece(owner={self.owner}, position={self.position})"
