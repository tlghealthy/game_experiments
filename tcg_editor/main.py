import pygame
import sys
from ui_system import UIManager, Panel, Button
from data_manager import DataManager
from editor_views import CardEditorView, LawEditorView, BattleSandboxView, EnemyEditorView

# Constants
WINDOW_WIDTH = 1600
WINDOW_HEIGHT = 900
FPS = 60

class MainEditor:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.RESIZABLE)
        pygame.display.set_caption("TCG Editor Scaffold")
        self.clock = pygame.time.Clock()
        self.running = True
        
        self.ui_manager = UIManager(WINDOW_WIDTH, WINDOW_HEIGHT)
        self.data_manager = DataManager()
        self.data_manager.load_all()
        
        self.current_view = None
        self.content_area = None
        
        self.setup_ui()

    def setup_ui(self):
        # Sidebar
        sidebar_width = 200
        sidebar = Panel(0, 0, sidebar_width, WINDOW_HEIGHT, anchor="stretch_vertical")
        sidebar.bg_color = (25, 25, 35)
        
        # Navigation Buttons
        buttons = [
            ("Battle Sandbox", self.show_sandbox),
            ("Card Editor", self.show_card_editor),
            ("Law Editor", self.show_law_editor),
            ("Enemy Editor", self.show_enemy_editor),
            ("Exit", self.quit)
        ]
        
        y = 20
        for text, callback in buttons:
            btn = Button(10, y, sidebar_width - 20, 40, text, callback)
            sidebar.add_child(btn)
            y += 50
            
        self.ui_manager.add_element(sidebar)
        
        # Content Area Container
        self.content_area = Panel(sidebar_width, 0, WINDOW_WIDTH - sidebar_width, WINDOW_HEIGHT, anchor="stretch")
        self.content_area.bg_color = (20, 20, 20)
        self.ui_manager.add_element(self.content_area)
        
        # Default view
        self.show_sandbox()

    def set_view(self, view_class):
        self.content_area.children = []
        # Calculate size based on current content area size (which might be resized)
        # Note: In a real system, we'd rely on the layout engine to resize the new child.
        # Here we manually set it to match the parent's current rect.
        w = self.content_area.rect.width
        h = self.content_area.rect.height
        
        # Use content_area's absolute position
        view = view_class(self.content_area.rect.x, self.content_area.rect.y, w, h, self.data_manager)
        self.content_area.add_child(view)
        self.current_view = view

    def show_sandbox(self):
        self.set_view(BattleSandboxView)
        
    def show_card_editor(self):
        self.set_view(CardEditorView)

    def show_law_editor(self):
        self.set_view(LawEditorView)

    def show_enemy_editor(self):
        self.set_view(EnemyEditorView)

    def quit(self):
        self.running = False

    def run(self):
        while self.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                
                # Handle fullscreen toggle
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_F11:
                        is_fullscreen = self.screen.get_flags() & pygame.FULLSCREEN
                        if is_fullscreen:
                            self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.RESIZABLE)
                        else:
                            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                            # Update UI manager size immediately
                            w, h = self.screen.get_size()
                            # Create a fake resize event to trigger UI update
                            resize_event = pygame.event.Event(pygame.VIDEORESIZE, {'w': w, 'h': h})
                            self.ui_manager.handle_event(resize_event)

                # UI Manager handles resizing and other inputs
                self.ui_manager.handle_event(event)
            
            self.ui_manager.update()
            
            self.screen.fill((20, 20, 20))
            self.ui_manager.draw(self.screen)
            
            pygame.display.flip()
            self.clock.tick(FPS)
            
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    app = MainEditor()
    app.run()

