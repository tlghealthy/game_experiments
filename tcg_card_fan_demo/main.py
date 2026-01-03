import pygame
import json
import math
import sys
import os

def load_config(path="config.json"):
    try:
        with open(path, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Config file {path} not found.")
        sys.exit(1)

class Card:
    def __init__(self, id_num, config):
        self.id = id_num
        self.width = config['cards']['width']
        self.height = config['cards']['height']
        self.color = tuple(config['cards']['color'])
        self.border_color = tuple(config['cards']['border_color'])
        self.text_color = tuple(config['cards']['text_color'])
        
        # Load background image if provided
        bg_image_path = config['cards'].get('background_image', '')
        self.image = None
        
        if bg_image_path:
            full_path = os.path.join(os.path.dirname(__file__), bg_image_path)
            if os.path.exists(full_path):
                try:
                    loaded_img = pygame.image.load(full_path).convert_alpha()
                    self.image = pygame.transform.scale(loaded_img, (self.width, self.height))
                except pygame.error as e:
                    print(f"Failed to load image {full_path}: {e}")
            else:
                print(f"Image not found: {full_path}")
        
        # Create the base surface if no image or fallback
        if self.image is None:
            self.surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            pygame.draw.rect(self.surface, self.color, (0, 0, self.width, self.height), border_radius=10)
            pygame.draw.rect(self.surface, self.border_color, (0, 0, self.width, self.height), 4, border_radius=10)
        else:
            self.surface = self.image.copy()
            # Draw border on top of image
            pygame.draw.rect(self.surface, self.border_color, (0, 0, self.width, self.height), 4, border_radius=10)
        
        # Draw ID text
        font = pygame.font.SysFont("Arial", 24, bold=True)
        text_surf = font.render(str(self.id), True, self.text_color)
        text_rect = text_surf.get_rect(center=(self.width // 2, self.height // 2))
        
        # Add a semi-transparent background for text readability if using image
        if self.image:
            bg_rect = text_rect.inflate(20, 10)
            s = pygame.Surface((bg_rect.width, bg_rect.height))
            s.set_alpha(180)
            s.fill((0,0,0))
            self.surface.blit(s, bg_rect)
            
        self.surface.blit(text_surf, text_rect)
        self.orig_surface = self.surface # Keep original for reference if needed

    def is_point_inside(self, point, center_pos, angle_deg):
        """
        Check if a point is inside the rotated card.
        point: (x, y) tuple
        center_pos: (cx, cy) tuple of the card center
        angle_deg: rotation angle in degrees
        """
        # Convert to local coordinates
        # 1. Translate point relative to center
        dx = point[0] - center_pos[0]
        dy = point[1] - center_pos[1]
        
        # 2. Rotate point by -angle to align with axis-aligned rect
        # Angle is in degrees, convert to radians
        # Note: Pygame rotates CCW, so we rotate the point CW (-angle) to un-rotate
        rad = math.radians(-angle_deg)
        cos_a = math.cos(rad)
        sin_a = math.sin(rad)
        
        local_x = dx * cos_a - dy * sin_a
        local_y = dx * sin_a + dy * cos_a
        
        # 3. Check bounds
        half_w = self.width / 2
        half_h = self.height / 2
        
        return (-half_w <= local_x <= half_w) and (-half_h <= local_y <= half_h)

def blit_rotate(surf, image, pos, angle):
    """
    Rotate an image around its center and blit it to the surface.
    pos is the center position where the image should be drawn.
    angle is in degrees.
    """
    rotated_image = pygame.transform.rotate(image, angle)
    new_rect = rotated_image.get_rect(center=pos)
    surf.blit(rotated_image, new_rect)

def main():
    pygame.init()
    
    # Load configuration
    config_path = os.path.join(os.path.dirname(__file__), "config.json")
    config = load_config(config_path)
    
    # Setup window
    width = config['window']['width']
    height = config['window']['height']
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("TCG Card Fan Demo")
    
    background_color = tuple(config['window']['background_color'])
    
    # Setup clock
    clock = pygame.time.Clock()
    
    # Create cards
    num_cards = config['cards']['count']
    cards = [Card(i + 1, config) for i in range(num_cards)]
    
    # Fan settings
    fan_radius = config['fan']['radius']
    center_y_offset = config['fan']['center_y_offset']
    max_angle_spread = config['fan']['max_angle_spread']
    hover_lift = config['fan'].get('hover_lift', 50) # Distance to lift card when hovered
    
    # Calculate pivot point
    pivot_x = width // 2
    pivot_y = height + center_y_offset
    
    running = True
    hovered_card_index = -1 # Track the currently hovered card index for hysteresis

    while running:
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_UP and len(cards) < 20:
                    cards.append(Card(len(cards) + 1, config))
                    hovered_card_index = -1 # Reset hover on list change
                elif event.key == pygame.K_DOWN and len(cards) > 0:
                    cards.pop()
                    hovered_card_index = -1 # Reset hover on list change
        
        # Logic Update
        mouse_pos = pygame.mouse.get_pos()
        
        # 1. Calculate base positions for all cards
        card_positions = [] # List of (x, y, angle)
        num_current_cards = len(cards)
        
        if num_current_cards > 0:
            angle_per_card = 10 
            total_spread = min(max_angle_spread, (num_current_cards - 1) * angle_per_card)
            
            if num_current_cards == 1:
                start_angle = 0
                step_angle = 0
            else:
                start_angle = total_spread / 2
                step_angle = total_spread / (num_current_cards - 1)
            
            for i in range(num_current_cards):
                angle = start_angle - (i * step_angle)
                rad_angle = math.radians(angle)
                
                # Standard position
                x = pivot_x - fan_radius * math.sin(rad_angle)
                y = pivot_y - fan_radius * math.cos(rad_angle)
                card_positions.append({'index': i, 'x': x, 'y': y, 'angle': angle, 'hovered': False})
        
        # 2. Detect Hover with Hysteresis
        # First, check if we are still hovering the currently hovered card (at its potentially modified position)
        new_hovered_index = -1
        
        if hovered_card_index != -1 and hovered_card_index < num_current_cards:
            # Re-calculate the lifted position for this card to check hit
            # We use the base angle for position calculation, but angle 0 for hit test as it is vertical
            base_pos = card_positions[hovered_card_index]
            angle = base_pos['angle']
            rad_angle = math.radians(angle)
            lifted_radius = fan_radius + hover_lift
            
            lifted_x = pivot_x - lifted_radius * math.sin(rad_angle)
            lifted_y = pivot_y - lifted_radius * math.cos(rad_angle)
            
            # Check hit against the vertical card (angle=0) at lifted pos
            if cards[hovered_card_index].is_point_inside(mouse_pos, (lifted_x, lifted_y), 0):
                new_hovered_index = hovered_card_index

        # If we lost the hover (or didn't have one), check all cards at their base positions
        # Iterate backwards (top-to-bottom visually)
        if new_hovered_index == -1:
             for i in range(num_current_cards - 1, -1, -1):
                pos_data = card_positions[i]
                if cards[i].is_point_inside(mouse_pos, (pos_data['x'], pos_data['y']), pos_data['angle']):
                    new_hovered_index = i
                    break
        
        hovered_card_index = new_hovered_index
        
        # 3. Apply Hover Effects (Update position/angle in card_positions for rendering)
        if hovered_card_index != -1 and hovered_card_index < len(card_positions):
            card_positions[hovered_card_index]['hovered'] = True
            
            # Lift
            angle = card_positions[hovered_card_index]['angle']
            rad_angle = math.radians(angle)
            lifted_radius = fan_radius + hover_lift
            
            new_x = pivot_x - lifted_radius * math.sin(rad_angle)
            new_y = pivot_y - lifted_radius * math.cos(rad_angle)
            
            card_positions[hovered_card_index]['x'] = new_x
            card_positions[hovered_card_index]['y'] = new_y
            
            # Make vertical
            card_positions[hovered_card_index]['angle'] = 0

        # Rendering
        screen.fill(background_color)
        
        # Draw non-hovered cards first
        for i in range(num_current_cards):
            if i == hovered_card_index:
                continue
            pos = card_positions[i]
            blit_rotate(screen, cards[i].surface, (pos['x'], pos['y']), pos['angle'])
            
        # Draw hovered card last (on top)
        if hovered_card_index != -1 and hovered_card_index < len(card_positions):
            pos = card_positions[hovered_card_index]
            blit_rotate(screen, cards[pos['index']].surface, (pos['x'], pos['y']), pos['angle'])
            
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
