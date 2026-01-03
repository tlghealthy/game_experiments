"""
Skill Tree Demo with Radial Layout
==================================

This script demonstrates how to display a simple skill tree using
`pygame`. Each node in the tree is defined by a JSON configuration
file (``config.json`` by default). Nodes are laid out in a radial
fashion: the first level of children is evenly distributed around the
root on a circle of fixed radius, and each subsequent level is laid out
around its parent on its own circle. This follows the general idea of
radial tree layouts where the first level is a special case with evenly
distributed nodes and deeper levels are placed within sectors around
their parent【298403605533757†L136-L142】. The layout algorithm here is
deliberately simple and will overlap nodes if there are many children,
but it illustrates the concept for demonstration purposes.

To run the demo, install ``pygame`` (e.g. ``pip install pygame``) and
execute this file. You can customise the tree by editing the
accompanying ``config.json`` file. Hovering over a node will display
its description in a tooltip.

"""

import json
import math
import os
import sys
from typing import List, Optional, Tuple

import pygame


class Node:
    """Represents a node in the skill tree."""

    def __init__(
        self,
        id: str,
        name: str,
        description: str,
        children: Optional[List["Node"]] = None,
        level: int = 0,
        node_radius: int = 30,
        line_width: int = 2,
        colors: Optional[dict] = None,
    ):
        self.id = id
        self.name = name
        self.description = description
        self.children: List[Node] = children or []
        self.level = level
        # Position will be assigned later
        self.x: float = 0.0
        self.y: float = 0.0
        # Configurable drawing parameters
        self.radius = node_radius
        self.line_width = line_width
        self.colors = colors or {
            "node_default": (100, 150, 200),
            "node_hovered": (200, 100, 100),
            "line": (150, 150, 150),
            "text": (255, 255, 255),
        }

    def draw(self, surface: pygame.Surface, font: pygame.font.Font, selected: bool = False) -> None:
        """
        Draw this node on the given surface. If ``selected`` is True,
        draw the node in a highlighted colour.
        """
        colour = self.colors["node_hovered"] if selected else self.colors["node_default"]
        pygame.draw.circle(surface, colour, (int(self.x), int(self.y)), self.radius)
        # Draw the label (node name) centred within the node
        label_surf = font.render(self.name, True, self.colors["text"])
        label_rect = label_surf.get_rect(center=(self.x, self.y))
        surface.blit(label_surf, label_rect)

    def draw_lines(self, surface: pygame.Surface) -> None:
        """
        Recursively draw lines from this node to its children.
        """
        for child in self.children:
            pygame.draw.line(
                surface,
                self.colors["line"],
                (int(self.x), int(self.y)),
                (int(child.x), int(child.y)),
                self.line_width,
            )
            child.draw_lines(surface)

    def get_hovered_node(self, pos: Tuple[int, int], zoom: float = 1.0) -> Optional["Node"]:
        """
        Return the node under the given mouse position (if any). This
        checks the current node and recursively checks children.
        
        :param pos: Mouse position in world coordinates
        :param zoom: Current zoom level to scale the radius check
        """
        dx = pos[0] - self.x
        dy = pos[1] - self.y
        # Scale radius by zoom to match visual size
        effective_radius = self.radius * zoom
        if math.hypot(dx, dy) <= effective_radius:
            return self
        for child in self.children:
            hovered = child.get_hovered_node(pos, zoom)
            if hovered:
                return hovered
        return None


def build_tree_from_flat(
    nodes_data: List[dict], settings: dict
) -> Node:
    """
    Build a tree of ``Node`` objects from a flat list of nodes with parent_id references.
    Validates IDs, checks for duplicates, and handles missing parent references.
    
    :param nodes_data: List of node dictionaries with id, name, description, and parent_id
    :param settings: Settings dictionary with node_radius, line_width, and colors
    :return: Root node of the tree
    :raises ValueError: If validation fails
    """
    # Extract settings with defaults
    node_radius = settings.get("node_radius", 30)
    line_width = settings.get("line_width", 2)
    colors_dict = settings.get("colors", {})
    colors = {
        "node_default": tuple(colors_dict.get("node_default", [100, 150, 200])),
        "node_hovered": tuple(colors_dict.get("node_hovered", [200, 100, 100])),
        "line": tuple(colors_dict.get("line", [150, 150, 150])),
        "text": tuple(colors_dict.get("text", [255, 255, 255])),
    }
    
    # Build dictionary mapping id -> Node
    nodes_by_id: dict[str, Node] = {}
    seen_ids = set()
    errors = []
    
    # First pass: create all nodes and validate IDs
    for node_data in nodes_data:
        node_id = node_data.get("id")
        if not node_id:
            errors.append(f"Node missing 'id' field: {node_data.get('name', 'Unnamed')}")
            continue
        
        if node_id in seen_ids:
            errors.append(f"Duplicate ID '{node_id}' found - each node must have a unique ID")
            continue
        
        seen_ids.add(node_id)
        name = node_data.get("name", "Unnamed")
        description = node_data.get("description", "")
        parent_id = node_data.get("parent_id")
        
        node = Node(
            id=node_id,
            name=name,
            description=description,
            node_radius=node_radius,
            line_width=line_width,
            colors=colors,
        )
        nodes_by_id[node_id] = node
    
    # Second pass: build parent-child relationships
    root_nodes = []
    for node_data in nodes_data:
        node_id = node_data.get("id")
        if not node_id or node_id not in nodes_by_id:
            continue
        
        parent_id = node_data.get("parent_id")
        node = nodes_by_id[node_id]
        
        if parent_id is None or parent_id == "":
            # This is a root node
            root_nodes.append(node)
        else:
            # Find parent and add this node as child
            if parent_id not in nodes_by_id:
                errors.append(
                    f"Node '{node.name}' (id: '{node_id}') references parent_id '{parent_id}' which does not exist"
                )
                continue
            parent = nodes_by_id[parent_id]
            parent.children.append(node)
    
    # Validate root nodes
    if len(root_nodes) == 0:
        errors.append("No root node found - at least one node must have null/missing parent_id")
    elif len(root_nodes) > 1:
        root_names = [node.name for node in root_nodes]
        errors.append(f"Multiple root nodes found (nodes without parent_id): {root_names}")
    
    # Log errors and raise if critical
    if errors:
        for error in errors:
            print(f"Config error: {error}")
        if len(root_nodes) == 0:
            raise ValueError("Cannot build tree: no valid root node found")
        if len(root_nodes) > 1:
            print("Warning: Multiple root nodes found. Using the first one.")
    
    # Calculate levels for all nodes
    if root_nodes:
        calculate_levels(root_nodes[0], 0)
        return root_nodes[0]
    else:
        raise ValueError("Cannot build tree: no valid root node found")


def calculate_levels(node: Node, level: int) -> None:
    """
    Recursively calculate and assign the level (distance from root) for each node.
    """
    node.level = level
    for child in node.children:
        calculate_levels(child, level + 1)


def assign_positions(
    node: Node,
    root_x: float,
    root_y: float,
    base_radius: float,
    radius_per_level: float,
    parent_angle: float = 0.0,
    parent_sector_size: float = 2 * math.pi,
) -> None:
    """
    Assign (x, y) positions to each node using a sector-based radial layout.
    
    All nodes at the same level are the same distance from the root.
    First-level children get equal angular sectors (360° / count).
    Deeper nodes are placed within their parent's sector.
    
    :param node: The node to position and recurse on.
    :param root_x: X-coordinate of the root node.
    :param root_y: Y-coordinate of the root node.
    :param base_radius: Distance from root for first-level children.
    :param radius_per_level: Additional distance per level from root.
    :param parent_angle: The angle of this node's parent (for sector calculation).
    :param parent_sector_size: The angular size of the parent's sector.
    """
    if node.level == 0:
        # Root node is at the center
        node.x = root_x
        node.y = root_y
        # First-level children get equal sectors around full circle
        if node.children:
            sector_size = (2 * math.pi) / len(node.children)
            for i, child in enumerate(node.children):
                child_angle = i * (2 * math.pi) / len(node.children)
                assign_positions(
                    child,
                    root_x,
                    root_y,
                    base_radius,
                    radius_per_level,
                    child_angle,
                    sector_size,
                )
    else:
        # Calculate distance from root based on level
        distance_from_root = base_radius + (node.level - 1) * radius_per_level
        
        # Calculate angle for this node
        if node.level == 1:
            # First-level children: use the angle passed from parent
            angle = parent_angle
        else:
            # Deeper nodes: place within parent's sector
            # Calculate position within the sector based on sibling index
            # We need to find this node's index among its siblings
            # Since we're recursing, we'll calculate based on the sector allocation
            # The parent has already allocated sectors, so we use the center of our allocated portion
            angle = parent_angle
        
        # Calculate position
        node.x = root_x + distance_from_root * math.cos(angle)
        node.y = root_y + distance_from_root * math.sin(angle)
        
        # Recursively position children within this node's sector
        if node.children:
            # Children get equal portions of this node's sector
            sector_size = parent_sector_size / len(node.children)
            for i, child in enumerate(node.children):
                # Calculate the center angle for this child's sector
                child_sector_start = parent_angle - parent_sector_size / 2 + i * sector_size
                child_angle = child_sector_start + sector_size / 2
                assign_positions(
                    child,
                    root_x,
                    root_y,
                    base_radius,
                    radius_per_level,
                    child_angle,
                    sector_size,
                )


def draw_tooltip(surface: pygame.Surface, font: pygame.font.Font, text: str, pos: Tuple[int, int]) -> None:
    """
    Draw a tooltip with the given text near the specified position.
    The tooltip will appear above and to the right of the mouse
    pointer, unless it would go off-screen, in which case it shifts
    within the window. The tooltip consists of a filled rectangle with
    a border and the rendered text inside.
    """
    lines = text.split("\n")
    padding = 5
    # Render each line and determine the maximum width and total height
    rendered_lines = [font.render(line, True, (0, 0, 0)) for line in lines]
    max_width = max((surf.get_width() for surf in rendered_lines), default=0)
    total_height = sum((surf.get_height() for surf in rendered_lines)) + (len(lines) - 1) * 2
    tooltip_width = max_width + 2 * padding
    tooltip_height = total_height + 2 * padding
    # Position the tooltip. Attempt to place it to the right and above the mouse
    x, y = pos
    tooltip_x = x + 20
    tooltip_y = y - tooltip_height - 10
    # Ensure tooltip stays within the window bounds
    window_width, window_height = surface.get_size()
    if tooltip_x + tooltip_width > window_width:
        tooltip_x = window_width - tooltip_width - 10
    if tooltip_y < 0:
        tooltip_y = y + 20
    # Draw background rectangle
    rect = pygame.Rect(tooltip_x, tooltip_y, tooltip_width, tooltip_height)
    pygame.draw.rect(surface, (255, 255, 210), rect)
    pygame.draw.rect(surface, (0, 0, 0), rect, 1)
    # Blit each line
    current_y = tooltip_y + padding
    for surf in rendered_lines:
        surface.blit(surf, (tooltip_x + padding, current_y))
        current_y += surf.get_height() + 2


def world_to_screen(x: float, y: float, zoom: float, pan_x: float, pan_y: float) -> Tuple[float, float]:
    """
    Convert world coordinates to screen coordinates using zoom and pan.
    Pan is in screen space (pixels), so it's independent of zoom.
    """
    screen_x = x * zoom + pan_x
    screen_y = y * zoom + pan_y
    return screen_x, screen_y


def screen_to_world(screen_x: float, screen_y: float, zoom: float, pan_x: float, pan_y: float) -> Tuple[float, float]:
    """
    Convert screen coordinates to world coordinates using inverse zoom and pan.
    Pan is in screen space (pixels), so it's independent of zoom.
    """
    world_x = (screen_x - pan_x) / zoom
    world_y = (screen_y - pan_y) / zoom
    return world_x, world_y


def run_demo(config_path: str = "config.json") -> None:
    """
    Run the skill tree demo. This function sets up Pygame, loads the
    configuration, constructs the node hierarchy, computes the layout,
    and enters the main event loop. Hovering over a node shows its
    description. Supports zooming with mouse wheel and panning by
    dragging with middle mouse button.
    """
    # Load the configuration
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Configuration file '{config_path}' not found.")
    with open(config_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    
    # Extract settings and nodes
    settings = data.get("settings", {})
    nodes_data = data.get("nodes", [])
    
    if not nodes_data:
        raise ValueError("Configuration file must contain a 'nodes' array")
    
    # Build tree from flat structure
    root_node = build_tree_from_flat(nodes_data, settings)
    
    # Extract layout settings with defaults
    base_radius = settings.get("base_radius", 200)
    radius_per_level = settings.get("radius_per_level", 120)
    background_color = tuple(settings.get("colors", {}).get("background", [30, 30, 30]))
    font_size = settings.get("font_size", 24)
    
    # Assign positions starting from the centre of the window; we will
    # recalculate positions if the window is resized.
    window_width, window_height = 800, 600
    assign_positions(root_node, window_width // 2, window_height // 2, base_radius, radius_per_level)
    
    # Initialise Pygame
    pygame.init()
    pygame.display.set_caption("Skill Tree Demo")
    screen = pygame.display.set_mode((window_width, window_height))
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, font_size)
    
    # Camera state
    zoom = 1.0
    pan_x = 0.0
    pan_y = 0.0
    min_zoom = 0.1
    max_zoom = 5.0
    zoom_speed = 0.1
    
    # Panning state
    is_panning = False
    pan_start_x = 0
    pan_start_y = 0
    pan_start_offset_x = 0.0
    pan_start_offset_y = 0.0
    
    running = True
    hovered_node: Optional[Node] = None
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
            elif event.type == pygame.VIDEORESIZE:
                # Handle window resize by updating positions relative to new centre
                window_width, window_height = event.w, event.h
                screen = pygame.display.set_mode((window_width, window_height), pygame.RESIZABLE)
                assign_positions(root_node, window_width // 2, window_height // 2, base_radius, radius_per_level)
            elif event.type == pygame.MOUSEWHEEL:
                # Zoom in/out at mouse position
                mouse_x, mouse_y = pygame.mouse.get_pos()
                # Get world coordinates of mouse before zoom
                world_x, world_y = screen_to_world(mouse_x, mouse_y, zoom, pan_x, pan_y)
                
                # Update zoom
                zoom_delta = zoom_speed * event.y
                new_zoom = max(min_zoom, min(max_zoom, zoom + zoom_delta))
                
                # Adjust pan to keep mouse position fixed in world space
                # After zoom, the same world point should be under the mouse
                new_screen_x = world_x * new_zoom + pan_x
                new_screen_y = world_y * new_zoom + pan_y
                pan_x = pan_x + (mouse_x - new_screen_x)
                pan_y = pan_y + (mouse_y - new_screen_y)
                
                zoom = new_zoom
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 2:  # Middle mouse button
                    is_panning = True
                    pan_start_x, pan_start_y = event.pos
                    pan_start_offset_x = pan_x
                    pan_start_offset_y = pan_y
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 2:  # Middle mouse button
                    is_panning = False
            elif event.type == pygame.MOUSEMOTION:
                if is_panning:
                    # Calculate pan delta in screen space (pixels)
                    dx = event.pos[0] - pan_start_x
                    dy = event.pos[1] - pan_start_y
                    pan_x = pan_start_offset_x + dx
                    pan_y = pan_start_offset_y + dy
        
        # Clear screen
        screen.fill(background_color)
        
        # Update hover detection (convert screen coords to world coords)
        mouse_pos_screen = pygame.mouse.get_pos()
        mouse_world_x, mouse_world_y = screen_to_world(mouse_pos_screen[0], mouse_pos_screen[1], zoom, pan_x, pan_y)
        hovered_node = root_node.get_hovered_node((mouse_world_x, mouse_world_y), zoom)
        
        # Draw connections with camera transform
        def draw_lines_transformed(node: Node) -> None:
            for child in node.children:
                # Transform world coordinates to screen coordinates
                start_x, start_y = world_to_screen(node.x, node.y, zoom, pan_x, pan_y)
                end_x, end_y = world_to_screen(child.x, child.y, zoom, pan_x, pan_y)
                pygame.draw.line(
                    screen,
                    node.colors["line"],
                    (int(start_x), int(start_y)),
                    (int(end_x), int(end_y)),
                    node.line_width,
                )
                draw_lines_transformed(child)
        
        draw_lines_transformed(root_node)
        
        # Draw nodes with camera transform
        def draw_nodes_transformed(node: Node) -> None:
            selected = node is hovered_node
            # Transform world coordinates to screen coordinates
            screen_x, screen_y = world_to_screen(node.x, node.y, zoom, pan_x, pan_y)
            # Store original position temporarily
            orig_x, orig_y = node.x, node.y
            node.x, node.y = screen_x, screen_y
            # Scale radius with zoom
            orig_radius = node.radius
            node.radius = int(orig_radius * zoom)
            node.draw(screen, font, selected)
            # Restore original values
            node.x, node.y = orig_x, orig_y
            node.radius = orig_radius
            for child in node.children:
                draw_nodes_transformed(child)
        
        draw_nodes_transformed(root_node)
        
        # Draw tooltip if hovering (use screen coordinates)
        if hovered_node:
            draw_tooltip(screen, font, hovered_node.description, mouse_pos_screen)
        
        # Update display
        pygame.display.flip()
        clock.tick(60)
    pygame.quit()


if __name__ == "__main__":
    # Allow the user to pass a custom config path via the command line
    cfg_path = sys.argv[1] if len(sys.argv) > 1 else "config.json"
    try:
        run_demo(cfg_path)
    except Exception as exc:
        print(f"Error running demo: {exc}")