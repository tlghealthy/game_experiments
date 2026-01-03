import pygame
import math
import os

class CardRenderer:
    def __init__(self):
        self.width = 200
        self.height = 280
        self.font_title = pygame.font.SysFont("Arial", 18, bold=True)
        self.font_body = pygame.font.SysFont("Arial", 14)
        self.font_cost = pygame.font.SysFont("Arial", 24, bold=True)
        self.cache = {}

    def render_card(self, card_data):
        # Generate a cache key based on content hash or ID + version
        # For editor, we might want to skip caching if editing, or cache by content hash
        # Simple ID-based cache for now, caller must clear cache if card changes
        card_id = card_data.get("id", "unknown")
        
        # If we really want live updates, we might need to skip cache or version it.
        # Let's skip cache for now to ensure correctness during editing.
        
        surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        
        # Background
        color = (100, 100, 150) # Default blue-ish
        if "attack" in card_data.get("tags", []):
            color = (150, 100, 100)
        elif "skill" in card_data.get("tags", []):
            color = (100, 150, 100)
            
        pygame.draw.rect(surface, color, (0, 0, self.width, self.height), border_radius=10)
        pygame.draw.rect(surface, (200, 200, 200), (0, 0, self.width, self.height), 4, border_radius=10)
        
        # Cost
        cost = str(card_data.get("cost", {}).get("ap", 0))
        pygame.draw.circle(surface, (50, 50, 200), (30, 30), 20)
        cost_surf = self.font_cost.render(cost, True, (255, 255, 255))
        cost_rect = cost_surf.get_rect(center=(30, 30))
        surface.blit(cost_surf, cost_rect)
        
        # Title
        name = card_data.get("name", "Unknown")
        title_surf = self.font_title.render(name, True, (255, 255, 255))
        # Shadow
        title_surf_s = self.font_title.render(name, True, (0, 0, 0))
        surface.blit(title_surf_s, (61, 21))
        surface.blit(title_surf, (60, 20))
        
        # Art Placeholder
        pygame.draw.rect(surface, (50, 50, 50), (20, 60, self.width - 40, 120))
        
        # Text/Effects
        y = 190
        effects = card_data.get("effects", [])
        for effect in effects:
            op = effect.get("op", "")
            args = effect.get("args", {})
            text = f"{op}: {args}"
            # Simple word wrap or truncation
            words = text.split()
            line = ""
            for word in words:
                test_line = line + word + " "
                if self.font_body.size(test_line)[0] < self.width - 40:
                    line = test_line
                else:
                    line_surf = self.font_body.render(line, True, (255, 255, 255))
                    surface.blit(line_surf, (20, y))
                    y += 16
                    line = word + " "
            if line:
                line_surf = self.font_body.render(line, True, (255, 255, 255))
                surface.blit(line_surf, (20, y))
                y += 16
                
        return surface

class HandView:
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)
        self.cards = [] # List of card_data
        self.renderer = CardRenderer()
        self.hovered_index = -1
        
        # Fan settings
        self.fan_radius = 600
        self.center_y_offset = 150 # Push the fan center down further so only tops are visible
        self.max_angle_spread = 60
        self.hover_lift = 50
        
        self.pivot_x = x + width // 2
        self.pivot_y = y + height + self.center_y_offset
        
        # Cache for surfaces to avoid re-render every frame if possible
        self.card_surfaces = {} # id -> surface

    def set_cards(self, cards):
        self.cards = cards
        # Clear cache logic if needed, or update
        
    def update(self):
        # Handle input
        mouse_pos = pygame.mouse.get_pos()
        
        # Calculate positions to check hover
        card_positions = self.calculate_card_positions()
        
        # Detect Hover with Hysteresis
        new_hovered_index = -1
        num_cards = len(self.cards)
        
        if self.hovered_index != -1 and self.hovered_index < num_cards:
            # Check lifted pos
            pos = card_positions[self.hovered_index]
            # When hovered, angle is 0 and y is lifted
            lifted_radius = self.fan_radius + self.hover_lift
            rad_angle = math.radians(pos['angle']) # This is base angle
            
            # Reconstruct lifted pos
            lifted_x = self.pivot_x - lifted_radius * math.sin(rad_angle)
            lifted_y = self.pivot_y - lifted_radius * math.cos(rad_angle)
            
            # Check hit (vertical box)
            if self.is_point_inside(mouse_pos, (lifted_x, lifted_y), 0, self.renderer.width, self.renderer.height):
                new_hovered_index = self.hovered_index
        
        if new_hovered_index == -1:
            for i in range(num_cards - 1, -1, -1):
                pos = card_positions[i]
                if self.is_point_inside(mouse_pos, (pos['x'], pos['y']), pos['angle'], self.renderer.width, self.renderer.height):
                    new_hovered_index = i
                    break
                    
        self.hovered_index = new_hovered_index

    def draw(self, surface):
        card_positions = self.calculate_card_positions()
        
        # Update hovered pos
        if self.hovered_index != -1 and self.hovered_index < len(card_positions):
            pos = card_positions[self.hovered_index]
            lifted_radius = self.fan_radius + self.hover_lift
            rad_angle = math.radians(pos['angle'])
            pos['x'] = self.pivot_x - lifted_radius * math.sin(rad_angle)
            pos['y'] = self.pivot_y - lifted_radius * math.cos(rad_angle)
            pos['angle'] = 0
            pos['hovered'] = True

        # Draw non-hovered
        for i, pos in enumerate(card_positions):
            if i == self.hovered_index: continue
            self.draw_card_at(surface, self.cards[i], pos)
            
        # Draw hovered
        if self.hovered_index != -1:
            pos = card_positions[self.hovered_index]
            self.draw_card_at(surface, self.cards[self.hovered_index], pos)

    def draw_card_at(self, surface, card_data, pos):
        card_surf = self.renderer.render_card(card_data)
        self.blit_rotate(surface, card_surf, (pos['x'], pos['y']), pos['angle'])

    def calculate_card_positions(self):
        positions = []
        num_cards = len(self.cards)
        if num_cards == 0: return positions
        
        angle_per_card = 10
        total_spread = min(self.max_angle_spread, (num_cards - 1) * angle_per_card)
        
        if num_cards == 1:
            start_angle = 0
            step_angle = 0
        else:
            start_angle = total_spread / 2
            step_angle = total_spread / (num_cards - 1)
            
        for i in range(num_cards):
            angle = start_angle - (i * step_angle)
            rad_angle = math.radians(angle)
            
            x = self.pivot_x - self.fan_radius * math.sin(rad_angle)
            y = self.pivot_y - self.fan_radius * math.cos(rad_angle)
            
            positions.append({'index': i, 'x': x, 'y': y, 'angle': angle, 'hovered': False})
            
        return positions

    def is_point_inside(self, point, center_pos, angle_deg, w, h):
        dx = point[0] - center_pos[0]
        dy = point[1] - center_pos[1]
        
        rad = math.radians(-angle_deg)
        cos_a = math.cos(rad)
        sin_a = math.sin(rad)
        
        local_x = dx * cos_a - dy * sin_a
        local_y = dx * sin_a + dy * cos_a
        
        half_w = w / 2
        half_h = h / 2
        
        return (-half_w <= local_x <= half_w) and (-half_h <= local_y <= half_h)

    def blit_rotate(self, surf, image, pos, angle):
        rotated_image = pygame.transform.rotate(image, angle)
        new_rect = rotated_image.get_rect(center=pos)
        surf.blit(rotated_image, new_rect)

