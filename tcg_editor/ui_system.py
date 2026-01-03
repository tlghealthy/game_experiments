import pygame

class UIManager:
    def __init__(self, screen_width, screen_height):
        self.elements = []
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.font = None
        self.focus_element = None

    def init_font(self):
        if not pygame.font.get_init():
            pygame.font.init()
        self.font = pygame.font.SysFont("Arial", 16)

    def handle_event(self, event):
        if event.type == pygame.VIDEORESIZE:
            self.screen_width = event.w
            self.screen_height = event.h
            for el in self.elements:
                el.on_resize(self.screen_width, self.screen_height)
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            # Check for focus changes or dropdown closing logic here if needed
            pass

        handled = False
        # Process in reverse order (topmost first)
        for el in reversed(self.elements):
            if el.handle_event(event):
                handled = True
                break
        return handled

    def update(self):
        for el in self.elements:
            el.update()

    def draw(self, surface):
        if self.font is None:
            self.init_font()
        for el in self.elements:
            el.draw(surface, self.font)

    def add_element(self, element):
        element.ui_manager = self
        self.elements.append(element)
        # Trigger initial resize/layout
        element.on_resize(self.screen_width, self.screen_height)

class UIElement:
    def __init__(self, x, y, width, height, anchor="top_left"):
        self.rect = pygame.Rect(x, y, width, height)
        self.base_rect = pygame.Rect(x, y, width, height) # Original relative pos/size
        self.anchor = anchor # top_left, top_right, bottom_left, bottom_right, stretch
        self.ui_manager = None
        self.visible = True
        self.children = []
        self.parent = None
        self.bg_color = None
        self.border_color = None
        self.border_width = 1

    def add_child(self, child):
        child.parent = self
        child.ui_manager = self.ui_manager
        self.children.append(child)
        # Initial resize relative to parent
        child.on_resize(self.rect.width, self.rect.height)

    def on_resize(self, parent_w, parent_h):
        # Basic anchoring logic
        if self.anchor == "top_left":
            pass # Keep x, y, width, height
        elif self.anchor == "top_right":
            # Keep y, width, height. Move x to stay same distance from right.
            # We need to know the offset from right. 
            pass 
        elif self.anchor == "stretch":
            # Stretch to fill remaining space from current x,y
            self.rect.width = max(1, parent_w - self.rect.x)
            self.rect.height = max(1, parent_h - self.rect.y)
        elif self.anchor == "stretch_vertical":
            self.rect.height = max(1, parent_h - self.rect.y)
        elif self.anchor == "stretch_horizontal":
            self.rect.width = max(1, parent_w - self.rect.x)
        
        # This is a very simplified layout system. 
        # For a robust editor, we might need something better later.
        
        for child in self.children:
            child.on_resize(self.rect.width, self.rect.height)

    def handle_event(self, event):
        if not self.visible:
            return False
        
        # Bubble down to children first (topmost children drawn last, so check them last? No, check last drawn first)
        for child in reversed(self.children):
            if child.handle_event(event):
                return True
        return False

    def update(self):
        for child in self.children:
            child.update()

    def draw(self, surface, font):
        if not self.visible:
            return
        
        if self.bg_color:
            pygame.draw.rect(surface, self.bg_color, self.rect)
        if self.border_color:
            pygame.draw.rect(surface, self.border_color, self.rect, self.border_width)

        for child in self.children:
            child.draw(surface, font)

class Button(UIElement):
    def __init__(self, x, y, width, height, text, callback, anchor="top_left"):
        super().__init__(x, y, width, height, anchor)
        self.text = text
        self.callback = callback
        self.bg_color = (60, 60, 60)
        self.hover_color = (80, 80, 80)
        self.text_color = (255, 255, 255)
        self.is_hovered = False

    def handle_event(self, event):
        if not self.visible: return False
        
        if event.type == pygame.MOUSEMOTION:
            # We need to check collision using global coordinates if possible, or relative
            # Since self.rect is relative to parent if parent draws it... wait.
            # In this system, self.rect seems to be treated as screen coordinates or parent-relative?
            # Looking at draw: child.draw(surface).
            # If parents don't adjust coordinate system, then self.rect must be absolute screen coords
            # OR parents must offset before calling child.draw.
            # Current implementation: Panel just calls child.draw. So all rects are absolute screen coords.
            # This makes layout hard if we move a parent. 
            # BUT for ScrollView we need relative. 
            # Let's assume for now rects are absolute unless we change the architecture.
            # FIX: To support ScrollView, we should probably switch to relative coordinates or use a viewport offset.
            # For now, let's assume absolute coordinates for everything except inside ScrollView where we might hack it.
            
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and self.is_hovered:
                if self.callback:
                    self.callback()
                return True
        return False

    def draw(self, surface, font):
        if not self.visible: return
        color = self.hover_color if self.is_hovered else self.bg_color
        pygame.draw.rect(surface, color, self.rect)
        pygame.draw.rect(surface, (100, 100, 100), self.rect, 1)
        
        text_surf = font.render(self.text, True, self.text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)
        surface.blit(text_surf, text_rect)

class Label(UIElement):
    def __init__(self, x, y, width, height, text, anchor="top_left"):
        super().__init__(x, y, width, height, anchor)
        self.text = text
        self.text_color = (200, 200, 200)
        self.align = "left" # left, center, right

    def draw(self, surface, font):
        if not self.visible: return
        text_surf = font.render(self.text, True, self.text_color)
        if self.align == "center":
            text_rect = text_surf.get_rect(center=self.rect.center)
        elif self.align == "right":
            text_rect = text_surf.get_rect(midright=self.rect.midright)
            text_rect.x -= 5
        else: # left
            text_rect = text_surf.get_rect(midleft=self.rect.midleft)
            text_rect.x += 5
        surface.blit(text_surf, text_rect)

class Panel(UIElement):
    def __init__(self, x, y, width, height, anchor="top_left"):
        super().__init__(x, y, width, height, anchor)
        self.bg_color = (40, 40, 40)
        self.border_color = (20, 20, 20)

class TextInput(UIElement):
    def __init__(self, x, y, width, height, text="", callback=None, anchor="top_left"):
        super().__init__(x, y, width, height, anchor)
        self.text = str(text) # Ensure string
        self.callback = callback
        self.bg_color = (30, 30, 30)
        self.active_color = (50, 50, 50)
        self.text_color = (255, 255, 255)
        self.active = False
        self.border_color = (100, 100, 100)

    def handle_event(self, event):
        if not self.visible: return False
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.active = not self.active
                return True
            else:
                self.active = False
        elif event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_RETURN:
                if self.callback:
                    self.callback(self.text)
                self.active = False
            elif event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
                if self.callback: # Live update? Maybe optional.
                    pass
            else:
                self.text += event.unicode
            return True
        return False

    def draw(self, surface, font):
        if not self.visible: return
        color = self.active_color if self.active else self.bg_color
        pygame.draw.rect(surface, color, self.rect)
        pygame.draw.rect(surface, self.border_color if self.active else (60,60,60), self.rect, 1)
        
        # Clip text if too long? For now just render.
        text_surf = font.render(self.text, True, self.text_color)
        text_rect = text_surf.get_rect(midleft=self.rect.midleft)
        text_rect.x += 5
        surface.blit(text_surf, text_rect)

class ScrollView(UIElement):
    def __init__(self, x, y, width, height, anchor="top_left"):
        super().__init__(x, y, width, height, anchor)
        self.scroll_y = 0
        self.content_height = 0
        self.scroll_speed = 20
        self.bg_color = (35, 35, 35)

    def add_child(self, child):
        # We don't change parent, but we handle drawing specially
        child.parent = self
        child.ui_manager = self.ui_manager
        self.children.append(child)
        # child.on_resize? We assume children in scroll view have fixed size or width=parent
        
        # Recalculate content height based on children
        self.update_content_height()

    def update_content_height(self):
        max_y = 0
        for child in self.children:
            # Assuming child.rect.y is relative to the scroll view top
            # But currently our system uses absolute coords. 
            # This is the tricky part. 
            # To make ScrollView work in this absolute coord system:
            # We treat child.rect as "virtual" absolute coords (if scroll was 0).
            # When drawing/event handling, we offset.
            
            # Actually, let's say child.rect stores the offset relative to ScrollView (0,0) being top-left of content.
            # No, that breaks the pattern.
            # Let's say child.rect stores the position relative to the ScrollView's top-left.
            bottom = child.rect.y + child.rect.height
            if bottom > max_y:
                max_y = bottom
        self.content_height = max_y + 20 # Padding

    def handle_event(self, event):
        if not self.visible: return False
        
        if event.type == pygame.MOUSEWHEEL:
            if self.rect.collidepoint(pygame.mouse.get_pos()):
                self.scroll_y -= event.y * self.scroll_speed
                self.scroll_y = max(0, min(self.scroll_y, max(0, self.content_height - self.rect.height)))
                return True
        
        # For children, we need to offset the mouse event or the child rect checking
        # Easier to temporarily shift child rects? No.
        # Check against virtual coordinates.
        
        # We need to intersect event pos with our viewport clip rect first
        if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP, pygame.MOUSEMOTION):
            if not self.rect.collidepoint(event.pos):
                return False
                
            # Create a localized event or offset the check
            # Since we can't easily modify the event pos non-destructively for other listeners,
            # let's just adjust logic in children? No, children are generic.
            
            # Hack: modify event.pos, pass to children, then restore.
            original_pos = event.pos
            # Mouse is at screen (X, Y).
            # Child is drawn at (child.x + self.rect.x, child.y + self.rect.y - scroll_y)
            # So we want to check if Mouse(X, Y) hits that.
            # That is equivalent to checking if Mouse(X, Y + scroll_y - self.rect.y - self.rect.x? No.)
            
            # Let's assume child.rect is relative to ScrollView (x=0, y=0 is top-left of content).
            # Screen Pos = self.rect.x + child.rect.x, self.rect.y + child.rect.y - scroll_y
            # We want to check collision in Child Space.
            # Child Space X = MouseX - self.rect.x
            # Child Space Y = MouseY - self.rect.y + scroll_y
            
            # But children expect to collide with absolute screen coordinates in their handle_event (e.g. rect.collidepoint(event.pos))
            # So we need to fake their rects being in the right place, OR fake the event.
            # If we fake the event, we need to shift it so it matches the child's "absolute" stored rect.
            # If child stores (10, 10) meaning "10,10 inside scrollview", then we want the event to look like it's at 10,10.
            # So we subtract scrollview offset and add scroll_y?
            
            # Let's define: Children of ScrollView must define their rect.x/y as RELATIVE to ScrollView top-left.
            # But the Button class uses rect.collidepoint(event.pos).
            # So if we pass the raw event, it will fail.
            # We must offset the event.pos to be relative to the ScrollView, effectively.
            
            # adj_pos = (event.pos[0] - self.rect.x, event.pos[1] - self.rect.y + self.scroll_y)
            # BUT wait, the generic UIElement.rect usually implies screen coordinates in this simple engine.
            # If we change that convention for ScrollView children, we must ensure they are never drawn/handled outside this context.
            
            adj_pos = (event.pos[0] - self.rect.x, event.pos[1] - self.rect.y + self.scroll_y)
            
            # Create a proxy event
            proxy_event = pygame.event.Event(event.type, **event.__dict__)
            proxy_event.pos = adj_pos
            
            for child in reversed(self.children):
                if child.handle_event(proxy_event):
                    return True
            return False
            
        return False

    def draw(self, surface, font):
        if not self.visible: return
        
        # Clip to viewport
        clip_rect = self.rect
        prev_clip = surface.get_clip()
        surface.set_clip(clip_rect)
        
        # Draw background
        pygame.draw.rect(surface, self.bg_color, self.rect)
        
        # Draw children
        # We need to translate them to screen coordinates
        # ScreenX = self.rect.x + child.rect.x
        # ScreenY = self.rect.y + child.rect.y - self.scroll_y
        
        # We can use a temporary offset surface? No, blit is faster.
        # We will modify the child's rect temporarily? A bit hacky but works for single thread.
        
        for child in self.children:
            # Save original
            orig_x, orig_y = child.rect.x, child.rect.y
            
            # Apply transform
            child.rect.x = self.rect.x + orig_x
            child.rect.y = self.rect.y + orig_y - int(self.scroll_y)
            
            # Draw if visible
            if child.rect.colliderect(clip_rect):
                child.draw(surface, font)
                
            # Restore
            child.rect.x, child.rect.y = orig_x, orig_y
            
        # Draw scrollbar
        if self.content_height > self.rect.height:
            bar_width = 10
            bar_height = max(20, (self.rect.height / self.content_height) * self.rect.height)
            bar_y = self.rect.y + (self.scroll_y / self.content_height) * self.rect.height
            
            scrollbar_rect = pygame.Rect(self.rect.right - bar_width - 2, bar_y, bar_width, bar_height)
            pygame.draw.rect(surface, (100, 100, 100), scrollbar_rect)
            
        surface.set_clip(prev_clip)

class Checkbox(UIElement):
    def __init__(self, x, y, width, height, label, checked=False, callback=None, anchor="top_left"):
        super().__init__(x, y, width, height, anchor)
        self.label = label
        self.checked = checked
        self.callback = callback
        self.bg_color = (30, 30, 30)
        self.check_color = (100, 200, 100)

    def handle_event(self, event):
        if not self.visible: return False
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.checked = not self.checked
                if self.callback:
                    self.callback(self.checked)
                return True
        return False

    def draw(self, surface, font):
        if not self.visible: return
        
        # Box
        box_size = min(self.rect.width, self.rect.height)
        box_rect = pygame.Rect(self.rect.x, self.rect.y + (self.rect.height - box_size)//2, box_size, box_size)
        
        pygame.draw.rect(surface, self.bg_color, box_rect)
        pygame.draw.rect(surface, (100, 100, 100), box_rect, 1)
        
        if self.checked:
            inner = box_rect.inflate(-6, -6)
            pygame.draw.rect(surface, self.check_color, inner)
            
        # Label
        text_surf = font.render(self.label, True, (200, 200, 200))
        text_rect = text_surf.get_rect(midleft=(box_rect.right + 10, box_rect.centery))
        surface.blit(text_surf, text_rect)

class Dropdown(UIElement):
    def __init__(self, x, y, width, height, options, selected_index=0, callback=None, anchor="top_left"):
        super().__init__(x, y, width, height, anchor)
        self.options = options
        self.selected_index = selected_index
        self.callback = callback
        self.expanded = False
        self.bg_color = (60, 60, 60)
        
    def handle_event(self, event):
        if not self.visible: return False
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.expanded:
                # Check clicks in expanded list
                # This is tricky because the expanded list is drawn on top and extends outside rect.
                # We need to calculate where it is.
                # Simplification: Draw list immediately below.
                
                # Height of list
                item_height = self.rect.height
                total_height = item_height * len(self.options)
                list_rect = pygame.Rect(self.rect.x, self.rect.bottom, self.rect.width, total_height)
                
                if list_rect.collidepoint(event.pos):
                    # Which item?
                    idx = (event.pos[1] - self.rect.bottom) // item_height
                    if 0 <= idx < len(self.options):
                        self.selected_index = idx
                        self.expanded = False
                        if self.callback:
                            self.callback(self.options[idx])
                    return True
                
                # Click outside closes it
                self.expanded = False
                
                # Check if we clicked the header itself to toggle (handled below but we just closed it)
                if self.rect.collidepoint(event.pos):
                    return True # Consumed
                    
            elif self.rect.collidepoint(event.pos):
                self.expanded = True
                return True
                
        return False

    def draw(self, surface, font):
        if not self.visible: return
        
        # Main Box
        pygame.draw.rect(surface, self.bg_color, self.rect)
        pygame.draw.rect(surface, (100, 100, 100), self.rect, 1)
        
        # Text
        text = self.options[self.selected_index] if 0 <= self.selected_index < len(self.options) else ""
        text_surf = font.render(str(text), True, (255, 255, 255))
        text_rect = text_surf.get_rect(midleft=(self.rect.x + 5, self.rect.centery))
        surface.blit(text_surf, text_rect)
        
        # Arrow
        arrow_color = (150, 150, 150)
        pygame.draw.polygon(surface, arrow_color, [
            (self.rect.right - 15, self.rect.centery - 2),
            (self.rect.right - 5, self.rect.centery - 2),
            (self.rect.right - 10, self.rect.centery + 3)
        ])
        
        # Expanded List (Draw this last or on a separate overlay layer ideally)
        # Note: In this simple loop, it might be drawn over by subsequent elements.
        # Proper UI systems use a separate 'overlay' pass.
        # For now, we rely on this being high in the z-order or just risk it.
        # A hack fix is to defer drawing the list.
        if self.expanded:
            item_height = self.rect.height
            for i, opt in enumerate(self.options):
                y = self.rect.bottom + i * item_height
                r = pygame.Rect(self.rect.x, y, self.rect.width, item_height)
                
                # Hover highlight
                mouse_pos = pygame.mouse.get_pos()
                color = (80, 80, 80) if r.collidepoint(mouse_pos) else (50, 50, 50)
                
                pygame.draw.rect(surface, color, r)
                pygame.draw.rect(surface, (100, 100, 100), r, 1)
                
                opt_surf = font.render(str(opt), True, (200, 200, 200))
                opt_rect = opt_surf.get_rect(midleft=(r.x + 5, r.centery))
                surface.blit(opt_surf, opt_rect)

class TagInput(UIElement):
    def __init__(self, x, y, width, height, tags=None, callback=None, anchor="top_left"):
        super().__init__(x, y, width, height, anchor)
        self.tags = tags if tags else []
        self.callback = callback
        self.bg_color = (30, 30, 30)
        self.input_text = ""
        self.active = False
        
    def handle_event(self, event):
        if not self.visible: return False
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.active = True
                
                # Check for tag deletion (clicking 'x' on a tag)
                # Need to calculate tag positions... duplication of logic in draw.
                # Ideally we cache rects.
                current_x = self.rect.x + 5
                current_y = self.rect.y + 5
                
                for i, tag in enumerate(self.tags):
                    # Approx size from string length is hard without font access here.
                    # We'll skip precise hit testing for deletion in this pass unless we refactor.
                    # Simple fallback: click last tag to remove? No, keyboard backspace.
                    pass
                return True
            else:
                self.active = False
                
        elif event.type == pygame.KEYDOWN and self.active:
            if event.key == pygame.K_RETURN or event.key == pygame.K_COMMA:
                if self.input_text.strip():
                    self.tags.append(self.input_text.strip())
                    self.input_text = ""
                    if self.callback:
                        self.callback(self.tags)
            elif event.key == pygame.K_BACKSPACE:
                if self.input_text:
                    self.input_text = self.input_text[:-1]
                elif self.tags:
                    self.tags.pop()
                    if self.callback:
                        self.callback(self.tags)
            else:
                self.input_text += event.unicode
            return True
        return False

    def draw(self, surface, font):
        if not self.visible: return
        
        # Background
        color = (50, 50, 50) if self.active else self.bg_color
        pygame.draw.rect(surface, color, self.rect)
        pygame.draw.rect(surface, (100, 100, 100), self.rect, 1)
        
        # Draw Tags
        current_x = self.rect.x + 5
        current_y = self.rect.y + 5
        row_height = 25
        
        for tag in self.tags:
            tag_surf = font.render(tag + " x", True, (0, 0, 0))
            tag_w = tag_surf.get_width() + 10
            
            if current_x + tag_w > self.rect.right:
                current_x = self.rect.x + 5
                current_y += row_height
                
            tag_rect = pygame.Rect(current_x, current_y, tag_w, 20)
            pygame.draw.rect(surface, (150, 200, 250), tag_rect, border_radius=4)
            
            t_r = tag_surf.get_rect(center=tag_rect.center)
            surface.blit(tag_surf, t_r)
            
            current_x += tag_w + 5
            
        # Draw Input Text
        if self.active:
            input_surf = font.render(self.input_text + "|", True, (255, 255, 255))
            surface.blit(input_surf, (current_x, current_y))

