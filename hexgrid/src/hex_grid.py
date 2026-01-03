"""Hexagonal grid coordinate system utilities.

Uses axial coordinates (q, r) for pointy-top hexagons.
"""

import math
from typing import Tuple, List

# Type aliases
HexCoord = Tuple[int, int]
PixelCoord = Tuple[float, float]


def hex_to_pixel(hex_coord: HexCoord, size: int, origin: PixelCoord) -> PixelCoord:
    """Convert axial hex coordinates to pixel coordinates (pointy-top).

    Args:
        hex_coord: Tuple of (q, r) in axial coordinates
        size: Hex size (distance from center to corner)
        origin: Pixel offset for the grid

    Returns:
        Tuple of (x, y) pixel coordinates
    """
    q, r = hex_coord
    x = size * (3/2 * q)
    y = size * (math.sqrt(3)/2 * q + math.sqrt(3) * r)
    return (x + origin[0], y + origin[1])


def pixel_to_hex(pixel: PixelCoord, size: int, origin: PixelCoord) -> HexCoord:
    """Convert pixel coordinates to axial hex coordinates (pointy-top).

    Args:
        pixel: Tuple of (x, y) pixel coordinates
        size: Hex size (distance from center to corner)
        origin: Pixel offset for the grid

    Returns:
        Tuple of (q, r) in axial coordinates (rounded to nearest hex)
    """
    x = (pixel[0] - origin[0]) / size
    y = (pixel[1] - origin[1]) / size

    q = 2/3 * x
    r = -1/3 * x + math.sqrt(3)/3 * y

    return axial_round(q, r)


def axial_round(q: float, r: float) -> HexCoord:
    """Round floating-point axial coordinates to nearest hex.

    Args:
        q: Floating-point q coordinate
        r: Floating-point r coordinate

    Returns:
        Tuple of (q, r) rounded to nearest integer hex
    """
    # Convert to cube coordinates
    z = -q - r

    # Round all three
    rq = round(q)
    rr = round(r)
    rz = round(z)

    # Recalculate the coordinate with the largest rounding difference
    q_diff = abs(rq - q)
    r_diff = abs(rr - r)
    z_diff = abs(rz - z)

    if q_diff > r_diff and q_diff > z_diff:
        rq = -rr - rz
    elif r_diff > z_diff:
        rr = -rq - rz

    return (rq, rr)


def get_neighbors(hex_coord: HexCoord, grid_width: int, grid_height: int) -> List[HexCoord]:
    """Get all valid neighboring hexagons (pointy-top orientation).

    Args:
        hex_coord: Tuple of (q, r) in axial coordinates
        grid_width: Width of the grid
        grid_height: Height of the grid

    Returns:
        List of valid neighbor coordinates
    """
    q, r = hex_coord

    # Pointy-top neighbor offsets
    offsets = [
        (+1,  0), (+1, -1), ( 0, -1),
        (-1,  0), (-1, +1), ( 0, +1)
    ]

    neighbors = []
    for dq, dr in offsets:
        neighbor = (q + dq, r + dr)
        if is_valid_hex(neighbor, grid_width, grid_height):
            neighbors.append(neighbor)

    return neighbors


def hex_distance(a: HexCoord, b: HexCoord) -> int:
    """Calculate distance between two hexagons in axial coordinates.

    Args:
        a: First hex coordinate (q, r)
        b: Second hex coordinate (q, r)

    Returns:
        Integer distance between the hexes
    """
    return (abs(a[0] - b[0]) +
            abs(a[0] + a[1] - b[0] - b[1]) +
            abs(a[1] - b[1])) // 2


def is_valid_hex(hex_coord: HexCoord, grid_width: int, grid_height: int) -> bool:
    """Check if a hex coordinate is within grid bounds.

    Args:
        hex_coord: Tuple of (q, r) in axial coordinates
        grid_width: Width of the grid
        grid_height: Height of the grid

    Returns:
        True if the hex is within bounds, False otherwise
    """
    q, r = hex_coord
    return 0 <= q < grid_width and 0 <= r < grid_height


def get_hex_corners(center: PixelCoord, size: int) -> List[PixelCoord]:
    """Get the 6 corner points of a hexagon (pointy-top).

    Args:
        center: Center position (x, y) in pixels
        size: Hex size (distance from center to corner)

    Returns:
        List of 6 corner points as (x, y) tuples
    """
    corners = []
    for i in range(6):
        angle_deg = 60 * i + 30  # +30 for pointy-top orientation
        angle_rad = math.pi / 180 * angle_deg
        x = center[0] + size * math.cos(angle_rad)
        y = center[1] + size * math.sin(angle_rad)
        corners.append((x, y))
    return corners


def apply_isometric_transform(point: PixelCoord, origin: PixelCoord = (0, 0)) -> PixelCoord:
    """Apply isometric transformation to a 2D point.

    Args:
        point: 2D point (x, y)
        origin: Origin point for the transformation

    Returns:
        Transformed point in isometric view
    """
    x = point[0] - origin[0]
    y = point[1] - origin[1]

    # Isometric projection (2:1 ratio for classic isometric view)
    iso_x = (x - y) * 0.866  # 0.866 ≈ sqrt(3)/2 for better hex fit
    iso_y = (x + y) * 0.5

    return (iso_x + origin[0], iso_y + origin[1])


def reverse_isometric_transform(point: PixelCoord, origin: PixelCoord = (0, 0)) -> PixelCoord:
    """Reverse isometric transformation back to 2D coordinates.

    Args:
        point: Point in isometric view
        origin: Origin point for the transformation

    Returns:
        Original 2D point (x, y)
    """
    iso_x = point[0] - origin[0]
    iso_y = point[1] - origin[1]

    # Inverse isometric transformation
    x = (iso_x / 0.866 + iso_y) / 2
    y = (iso_y - iso_x / 0.866) / 2

    return (x + origin[0], y + origin[1])


def hex_to_pixel_isometric(hex_coord: HexCoord, size: int, origin: PixelCoord) -> PixelCoord:
    """Convert axial hex coordinates to isometric pixel coordinates.

    Args:
        hex_coord: Tuple of (q, r) in axial coordinates
        size: Hex size (distance from center to corner)
        origin: Pixel offset for the grid

    Returns:
        Tuple of (x, y) pixel coordinates in isometric view
    """
    # First get flat 2D coordinates
    flat_point = hex_to_pixel(hex_coord, size, (0, 0))
    # Apply isometric transformation
    iso_point = apply_isometric_transform(flat_point, (0, 0))
    return (iso_point[0] + origin[0], iso_point[1] + origin[1])


def pixel_to_hex_isometric(pixel: PixelCoord, size: int, origin: PixelCoord) -> HexCoord:
    """Convert isometric pixel coordinates to axial hex coordinates.

    Args:
        pixel: Tuple of (x, y) pixel coordinates in isometric view
        size: Hex size (distance from center to corner)
        origin: Pixel offset for the grid

    Returns:
        Tuple of (q, r) in axial coordinates (rounded to nearest hex)
    """
    # Reverse the isometric transformation first
    flat_point = reverse_isometric_transform(
        (pixel[0] - origin[0], pixel[1] - origin[1]),
        (0, 0)
    )
    # Then convert to hex coordinates
    return pixel_to_hex((flat_point[0], flat_point[1]), size, (0, 0))


def get_hex_corners_isometric(center: PixelCoord, size: int) -> List[PixelCoord]:
    """Get the 6 corner points of a hexagon in isometric view.

    Args:
        center: Center position (x, y) in isometric pixels
        size: Hex size (distance from center to corner)

    Returns:
        List of 6 corner points as (x, y) tuples in isometric view
    """
    corners = []
    for i in range(6):
        angle_deg = 60 * i + 30  # +30 for pointy-top orientation
        angle_rad = math.pi / 180 * angle_deg
        x = size * math.cos(angle_rad)
        y = size * math.sin(angle_rad)
        # Apply isometric transform to each corner relative to center
        iso_corner = apply_isometric_transform((x, y), (0, 0))
        corners.append((center[0] + iso_corner[0], center[1] + iso_corner[1]))
    return corners
