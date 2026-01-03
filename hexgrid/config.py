"""Game configuration constants."""

# Grid configuration
GRID_WIDTH = 15
GRID_HEIGHT = 15
HEX_SIZE = 30  # Pixels from center to corner

# Display configuration
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 900
FPS = 60

# Colors (R, G, B)
COLOR_BACKGROUND = (20, 20, 30)
COLOR_HEX_OUTLINE = (100, 100, 120)
COLOR_HEX_FILL = (30, 30, 40)
COLOR_HIGHLIGHT = (200, 200, 50)
COLOR_VALID_MOVE = (100, 200, 100)
COLOR_PLAYER_1 = (50, 150, 255)
COLOR_PLAYER_2 = (255, 100, 50)
COLOR_TEXT = (255, 255, 255)

# Player constants
PLAYER_1 = 1
PLAYER_2 = 2

# Initial piece positions
# Player 1 starts on the left side (q in [0, 1])
PLAYER_1_START = [(0, 5), (0, 10), (1, 3), (1, 8), (1, 13)]

# Player 2 starts on the right side (q in [13, 14])
PLAYER_2_START = [(14, 5), (14, 10), (13, 3), (13, 8), (13, 13)]

# Piece rendering
PIECE_RADIUS = 15  # Radius of the piece circle
