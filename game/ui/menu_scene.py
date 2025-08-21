"""
Main Menu Scene Module
"""
import pygame
from game.ui.scene import Scene
from game.core.game_state import GameState

class MenuScene(Scene):
    """
    Main menu scene for the game
    Displays title and main options
    """
    def __init__(self, game_manager):
        """Initialize the menu scene"""
        super().__init__(game_manager)
        self.buttons = []
        self.hover_button = None
        
        # Background color - dark blue with a hint of purple (Warhammer 40K theme)
        self.bg_color = (20, 20, 40)
        
        # Title with gradient effect parameters
        self.title_colors = [
            (180, 20, 40),  # Dark red
            (200, 40, 60),  # Medium red
            (220, 60, 80)   # Bright red
        ]
        self.title_cycle_speed = 0.05
        self.color_index = 0
        
    def enter(self):
        """Called when entering the menu scene"""
        # Reset button hover state
        self.hover_button = None
        
    def handle_event(self, event):
        """Handle pygame events"""
        if event.type == pygame.MOUSEMOTION:
            # Check for button hover
            mouse_pos = pygame.mouse.get_pos()
            self.hover_button = None
            for button_info in self.buttons:
                if self.is_point_inside_rect(mouse_pos, button_info["rect"]):
                    self.hover_button = button_info["id"]
                    break
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left mouse button
                mouse_pos = pygame.mouse.get_pos()
                for button_info in self.buttons:
                    if self.is_point_inside_rect(mouse_pos, button_info["rect"]):
                        self._handle_button_click(button_info["id"])
                        break
        
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                if self.hover_button:
                    self._handle_button_click(self.hover_button)
            elif event.key == pygame.K_ESCAPE:
                # Quit the game when pressing Escape from the main menu
                pygame.event.post(pygame.event.Event(pygame.QUIT))
                
    def update(self):
        """Update the menu scene"""
        # Update title color cycle
        self.color_index = (self.color_index + self.title_cycle_speed) % len(self.title_colors)
        
    def render(self, screen):
        """Render the menu scene"""
        # Fill the background
        screen.fill(self.bg_color)
        
        # Draw the game title with gradient effect
        title_text = "WARHAMMER 40K"
        subtitle_text = "HEROES OF THE IMPERIUM"
        
        # Calculate color based on interpolation between two colors
        color_idx_int = int(self.color_index)
        color_idx_frac = self.color_index - color_idx_int
        color1 = self.title_colors[color_idx_int]
        color2 = self.title_colors[(color_idx_int + 1) % len(self.title_colors)]
        
        title_color = tuple(
            int(color1[i] * (1 - color_idx_frac) + color2[i] * color_idx_frac)
            for i in range(3)
        )
        
        screen_width, screen_height = screen.get_size()
        
        # Draw title
        title_pos = (screen_width // 2, screen_height // 4)
        self.draw_text(screen, title_text, title_pos, "title", title_color, True)
        
        # Draw subtitle
        subtitle_pos = (screen_width // 2, screen_height // 4 + 80)
        self.draw_text(screen, subtitle_text, subtitle_pos, "large", title_color, True)
        
        # Reset the buttons list
        self.buttons = []
        
        # Draw menu buttons
        button_width = 300
        button_height = 60
        button_spacing = 20
        
        # New game button
        new_game_rect = self.draw_button(
            screen, "NEW GAME", 
            (screen_width // 2, screen_height // 2 + 40),
            (button_width, button_height),
            hover=self.hover_button == "new_game"
        )
        self.buttons.append({"id": "new_game", "rect": new_game_rect})
        
        # Load game button
        load_game_rect = self.draw_button(
            screen, "LOAD GAME", 
            (screen_width // 2, screen_height // 2 + 40 + button_height + button_spacing),
            (button_width, button_height),
            hover=self.hover_button == "load_game"
        )
        self.buttons.append({"id": "load_game", "rect": load_game_rect})
        
        # Options button
        options_rect = self.draw_button(
            screen, "OPTIONS", 
            (screen_width // 2, screen_height // 2 + 40 + (button_height + button_spacing) * 2),
            (button_width, button_height),
            hover=self.hover_button == "options"
        )
        self.buttons.append({"id": "options", "rect": options_rect})
        
        # Quit button
        quit_rect = self.draw_button(
            screen, "QUIT", 
            (screen_width // 2, screen_height // 2 + 40 + (button_height + button_spacing) * 3),
            (button_width, button_height),
            hover=self.hover_button == "quit"
        )
        self.buttons.append({"id": "quit", "rect": quit_rect})
        
        # Draw footer text
        footer_text = "© 2023 Fan Project - Not affiliated with Games Workshop"
        footer_pos = (screen_width // 2, screen_height - 30)
        self.draw_text(screen, footer_text, footer_pos, "small", (150, 150, 150), True)
        
    def _handle_button_click(self, button_id):
        """Handle button clicks"""
        if button_id == "new_game":
            # Transition to difficulty selection first
            self.game_manager.change_state(GameState.DIFFICULTY_SELECT)
        elif button_id == "load_game":
            # Go to save/load scene in load mode
            self.game_manager.scenes[GameState.SAVE_LOAD].set_mode("load")
            self.game_manager.change_state(GameState.SAVE_LOAD)
        elif button_id == "options":
            # Go to options scene
            self.game_manager.change_state(GameState.OPTIONS)
        elif button_id == "quit":
            # Quit the game
            pygame.event.post(pygame.event.Event(pygame.QUIT)) 