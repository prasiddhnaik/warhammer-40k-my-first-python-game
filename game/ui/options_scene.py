"""
Options Scene Module
Handles game settings and configuration
"""
import pygame
from game.ui.scene import Scene
from game.core.game_state import GameState

class OptionsScene(Scene):
    """
    Options menu scene for game settings
    """
    def __init__(self, game_manager):
        """Initialize the options scene"""
        super().__init__(game_manager)
        self.buttons = []
        self.sliders = []
        self.hover_button = None
        self.hover_slider = None
        self.dragging_slider = None
        
        # Background color
        self.bg_color = (30, 30, 50)
        
        # Current settings
        self.settings = {
            "master_volume": 0.7,
            "music_volume": 0.5,
            "sfx_volume": 0.8,
            "fullscreen": False,
            "difficulty": "normal",
            "auto_save": True,
            "show_damage_numbers": True,
            "show_move_preview": True,
            "screen_shake": True,
            "particle_effects": True
        }
        
        # Load current settings
        self._load_current_settings()
        
        # Setting categories
        self.categories = ["Audio", "Graphics", "Gameplay", "Controls"]
        self.current_category = "Audio"
        
    def _load_current_settings(self):
        """Load current settings from game manager"""
        if hasattr(self.game_manager, 'audio_system'):
            audio = self.game_manager.audio_system
            self.settings["master_volume"] = audio.master_volume
            self.settings["music_volume"] = audio.music_volume
            self.settings["sfx_volume"] = audio.sfx_volume
        
        # Load other settings as available
        
    def enter(self):
        """Called when entering the options scene"""
        self.hover_button = None
        self.hover_slider = None
        self.dragging_slider = None
        self._load_current_settings()
    
    def handle_event(self, event):
        """Handle pygame events"""
        if event.type == pygame.MOUSEMOTION:
            # Handle button and slider hover
            mouse_pos = pygame.mouse.get_pos()
            self.hover_button = None
            self.hover_slider = None
            
            # Check button hover
            for button_info in self.buttons:
                if self.is_point_inside_rect(mouse_pos, button_info["rect"]):
                    self.hover_button = button_info["id"]
                    break
            
            # Check slider hover
            for slider_info in self.sliders:
                if self.is_point_inside_rect(mouse_pos, slider_info["rect"]):
                    self.hover_slider = slider_info["id"]
                    break
            
            # Handle slider dragging
            if self.dragging_slider:
                self._handle_slider_drag(mouse_pos)
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left mouse button
                mouse_pos = pygame.mouse.get_pos()
                
                # Check button clicks
                for button_info in self.buttons:
                    if self.is_point_inside_rect(mouse_pos, button_info["rect"]):
                        self._handle_button_click(button_info["id"])
                        return
                
                # Check slider clicks
                for slider_info in self.sliders:
                    if self.is_point_inside_rect(mouse_pos, slider_info["rect"]):
                        self.dragging_slider = slider_info["id"]
                        self._handle_slider_drag(mouse_pos)
                        return
        
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:  # Left mouse button
                self.dragging_slider = None
        
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                # Return to main menu
                self._apply_settings()
                self.game_manager.change_state(GameState.MAIN_MENU)
    
    def update(self):
        """Update the options scene"""
        pass
    
    def render(self, screen):
        """Render the options scene"""
        # Fill the background
        screen.fill(self.bg_color)
        
        screen_width, screen_height = screen.get_size()
        
        # Draw title
        title_pos = (screen_width // 2, 60)
        self.draw_text(screen, "OPTIONS", title_pos, "large", (255, 255, 255), True)
        
        # Reset UI element lists
        self.buttons = []
        self.sliders = []
        
        # Draw category tabs
        self._draw_category_tabs(screen)
        
        # Draw settings based on current category
        if self.current_category == "Audio":
            self._draw_audio_settings(screen)
        elif self.current_category == "Graphics":
            self._draw_graphics_settings(screen)
        elif self.current_category == "Gameplay":
            self._draw_gameplay_settings(screen)
        elif self.current_category == "Controls":
            self._draw_controls_settings(screen)
        
        # Draw bottom buttons
        self._draw_bottom_buttons(screen)
    
    def _draw_category_tabs(self, screen):
        """Draw category selection tabs"""
        screen_width, screen_height = screen.get_size()
        
        tab_width = 150
        tab_height = 40
        tab_spacing = 10
        start_x = (screen_width - (len(self.categories) * tab_width + (len(self.categories) - 1) * tab_spacing)) // 2
        tab_y = 120
        
        for i, category in enumerate(self.categories):
            tab_x = start_x + i * (tab_width + tab_spacing)
            
            # Determine tab colors
            if category == self.current_category:
                bg_color = (80, 120, 160)
                text_color = (255, 255, 255)
            else:
                bg_color = (60, 60, 80)
                text_color = (200, 200, 200)
            
            # Draw tab
            tab_rect = self.draw_button(
                screen, category.upper(),
                (tab_x + tab_width // 2, tab_y + tab_height // 2),
                (tab_width, tab_height),
                hover=self.hover_button == f"tab_{category}",
                centered=True,
                bg_color=bg_color,
                text_color=text_color
            )
            
            self.buttons.append({"id": f"tab_{category}", "rect": tab_rect})
    
    def _draw_audio_settings(self, screen):
        """Draw audio settings"""
        screen_width, screen_height = screen.get_size()
        
        y_start = 200
        y_spacing = 80
        
        # Master Volume
        self._draw_volume_slider(screen, "Master Volume", "master_volume", 
                                screen_width // 2, y_start)
        
        # Music Volume
        self._draw_volume_slider(screen, "Music Volume", "music_volume",
                                screen_width // 2, y_start + y_spacing)
        
        # SFX Volume
        self._draw_volume_slider(screen, "Sound Effects", "sfx_volume",
                                screen_width // 2, y_start + y_spacing * 2)
    
    def _draw_graphics_settings(self, screen):
        """Draw graphics settings"""
        screen_width, screen_height = screen.get_size()
        
        y_start = 200
        y_spacing = 80
        
        # Fullscreen toggle
        self._draw_toggle_setting(screen, "Fullscreen", "fullscreen",
                                 screen_width // 2, y_start)
        
        # Screen shake toggle
        self._draw_toggle_setting(screen, "Screen Shake", "screen_shake",
                                 screen_width // 2, y_start + y_spacing)
        
        # Particle effects toggle
        self._draw_toggle_setting(screen, "Particle Effects", "particle_effects",
                                 screen_width // 2, y_start + y_spacing * 2)
    
    def _draw_gameplay_settings(self, screen):
        """Draw gameplay settings"""
        screen_width, screen_height = screen.get_size()
        
        y_start = 200
        y_spacing = 80
        
        # Difficulty setting
        self._draw_choice_setting(screen, "Difficulty", "difficulty",
                                 ["easy", "normal", "hard", "expert"],
                                 screen_width // 2, y_start)
        
        # Auto-save toggle
        self._draw_toggle_setting(screen, "Auto-Save", "auto_save",
                                 screen_width // 2, y_start + y_spacing)
        
        # Show damage numbers
        self._draw_toggle_setting(screen, "Show Damage Numbers", "show_damage_numbers",
                                 screen_width // 2, y_start + y_spacing * 2)
        
        # Show move preview
        self._draw_toggle_setting(screen, "Show Move Preview", "show_move_preview",
                                 screen_width // 2, y_start + y_spacing * 3)
    
    def _draw_controls_settings(self, screen):
        """Draw control settings"""
        screen_width, screen_height = screen.get_size()
        
        # Draw control bindings information
        controls_info = [
            "CURRENT CONTROLS:",
            "",
            "ESC - Return to menu",
            "SPACE - End turn",
            "D - Toggle debug mode",
            "F11 - Toggle fullscreen",
            "Mouse - Select units and targets",
            "Left Click - Confirm action",
            "Right Click - Cancel action"
        ]
        
        y_start = 200
        for i, line in enumerate(controls_info):
            y_pos = y_start + i * 30
            color = (255, 255, 255) if line.startswith("CURRENT") else (200, 200, 200)
            self.draw_text(screen, line, (screen_width // 2, y_pos), 
                          "medium" if line.startswith("CURRENT") else "small", 
                          color, True)
    
    def _draw_volume_slider(self, screen, label: str, setting_key: str, x: int, y: int):
        """Draw a volume slider"""
        # Draw label
        self.draw_text(screen, label, (x, y - 25), "medium", (255, 255, 255), True)
        
        # Slider dimensions
        slider_width = 300
        slider_height = 20
        slider_rect = pygame.Rect(x - slider_width // 2, y, slider_width, slider_height)
        
        # Draw slider background
        pygame.draw.rect(screen, (60, 60, 60), slider_rect)
        pygame.draw.rect(screen, (100, 100, 100), slider_rect, 2)
        
        # Draw slider fill
        fill_width = int(slider_width * self.settings[setting_key])
        fill_rect = pygame.Rect(slider_rect.left, slider_rect.top, fill_width, slider_height)
        pygame.draw.rect(screen, (100, 150, 200), fill_rect)
        
        # Draw slider handle
        handle_x = slider_rect.left + fill_width
        handle_rect = pygame.Rect(handle_x - 5, slider_rect.top - 5, 10, slider_height + 10)
        color = (150, 200, 255) if self.hover_slider == setting_key else (120, 170, 220)
        pygame.draw.rect(screen, color, handle_rect)
        
        # Draw percentage
        percentage = int(self.settings[setting_key] * 100)
        self.draw_text(screen, f"{percentage}%", (x, y + 35), "small", (200, 200, 200), True)
        
        # Add to sliders list
        self.sliders.append({"id": setting_key, "rect": slider_rect})
    
    def _draw_toggle_setting(self, screen, label: str, setting_key: str, x: int, y: int):
        """Draw a toggle setting"""
        # Draw label
        self.draw_text(screen, label, (x - 100, y), "medium", (255, 255, 255))
        
        # Toggle button
        button_width = 80
        button_height = 30
        button_x = x + 100
        
        is_enabled = self.settings[setting_key]
        button_text = "ON" if is_enabled else "OFF"
        button_color = (100, 150, 100) if is_enabled else (150, 100, 100)
        
        toggle_rect = self.draw_button(
            screen, button_text,
            (button_x, y),
            (button_width, button_height),
            hover=self.hover_button == f"toggle_{setting_key}",
            centered=True,
            bg_color=button_color
        )
        
        self.buttons.append({"id": f"toggle_{setting_key}", "rect": toggle_rect})
    
    def _draw_choice_setting(self, screen, label: str, setting_key: str, 
                           choices: list, x: int, y: int):
        """Draw a multiple choice setting"""
        # Draw label
        self.draw_text(screen, label, (x - 100, y), "medium", (255, 255, 255))
        
        # Current choice
        current_choice = self.settings[setting_key]
        
        # Previous button
        prev_rect = self.draw_button(
            screen, "<",
            (x + 50, y),
            (30, 30),
            hover=self.hover_button == f"prev_{setting_key}",
            centered=True
        )
        self.buttons.append({"id": f"prev_{setting_key}", "rect": prev_rect})
        
        # Current choice display
        self.draw_text(screen, current_choice.upper(), (x + 100, y), "medium", 
                      (255, 255, 255), True)
        
        # Next button
        next_rect = self.draw_button(
            screen, ">",
            (x + 150, y),
            (30, 30),
            hover=self.hover_button == f"next_{setting_key}",
            centered=True
        )
        self.buttons.append({"id": f"next_{setting_key}", "rect": next_rect})
    
    def _draw_bottom_buttons(self, screen):
        """Draw bottom navigation buttons"""
        screen_width, screen_height = screen.get_size()
        
        button_y = screen_height - 80
        button_width = 120
        button_height = 40
        
        # Apply button
        apply_rect = self.draw_button(
            screen, "APPLY",
            (screen_width // 2 - 80, button_y),
            (button_width, button_height),
            hover=self.hover_button == "apply",
            centered=True,
            bg_color=(100, 150, 100)
        )
        self.buttons.append({"id": "apply", "rect": apply_rect})
        
        # Cancel button
        cancel_rect = self.draw_button(
            screen, "CANCEL",
            (screen_width // 2 + 80, button_y),
            (button_width, button_height),
            hover=self.hover_button == "cancel",
            centered=True,
            bg_color=(150, 100, 100)
        )
        self.buttons.append({"id": "cancel", "rect": cancel_rect})
    
    def _handle_button_click(self, button_id):
        """Handle button clicks"""
        if button_id.startswith("tab_"):
            # Category tab clicked
            category = button_id[4:]
            self.current_category = category
        
        elif button_id.startswith("toggle_"):
            # Toggle setting clicked
            setting_key = button_id[7:]
            self.settings[setting_key] = not self.settings[setting_key]
            self._apply_immediate_setting(setting_key)
        
        elif button_id.startswith("prev_") or button_id.startswith("next_"):
            # Choice setting navigation
            direction = button_id[:4]
            setting_key = button_id[5:]
            self._cycle_choice_setting(setting_key, direction == "next")
        
        elif button_id == "apply":
            # Apply all settings
            self._apply_settings()
            self.game_manager.change_state(GameState.MAIN_MENU)
        
        elif button_id == "cancel":
            # Cancel changes and return
            self._load_current_settings()
            self.game_manager.change_state(GameState.MAIN_MENU)
    
    def _handle_slider_drag(self, mouse_pos):
        """Handle slider dragging"""
        if not self.dragging_slider:
            return
        
        # Find the slider being dragged
        slider_info = None
        for slider in self.sliders:
            if slider["id"] == self.dragging_slider:
                slider_info = slider
                break
        
        if slider_info:
            slider_rect = slider_info["rect"]
            # Calculate new value based on mouse position
            relative_x = mouse_pos[0] - slider_rect.left
            new_value = max(0.0, min(1.0, relative_x / slider_rect.width))
            
            # Update setting
            self.settings[self.dragging_slider] = new_value
            self._apply_immediate_setting(self.dragging_slider)
    
    def _cycle_choice_setting(self, setting_key: str, forward: bool):
        """Cycle through choice options"""
        if setting_key == "difficulty":
            choices = ["easy", "normal", "hard", "expert"]
            current_index = choices.index(self.settings[setting_key])
            
            if forward:
                new_index = (current_index + 1) % len(choices)
            else:
                new_index = (current_index - 1) % len(choices)
            
            self.settings[setting_key] = choices[new_index]
    
    def _apply_immediate_setting(self, setting_key: str):
        """Apply settings that should take effect immediately"""
        if setting_key in ["master_volume", "music_volume", "sfx_volume"]:
            if hasattr(self.game_manager, 'audio_system'):
                audio = self.game_manager.audio_system
                if setting_key == "master_volume":
                    audio.set_master_volume(self.settings[setting_key])
                elif setting_key == "music_volume":
                    audio.set_music_volume(self.settings[setting_key])
                elif setting_key == "sfx_volume":
                    audio.set_sfx_volume(self.settings[setting_key])
        
        elif setting_key == "fullscreen":
            # Toggle fullscreen mode
            if self.settings[setting_key]:
                pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
            else:
                pygame.display.set_mode((1280, 720))
    
    def _apply_settings(self):
        """Apply all settings to the game"""
        # Audio settings
        if hasattr(self.game_manager, 'audio_system'):
            audio = self.game_manager.audio_system
            audio.set_master_volume(self.settings["master_volume"])
            audio.set_music_volume(self.settings["music_volume"])
            audio.set_sfx_volume(self.settings["sfx_volume"])
        
        # Graphics settings
        if self.settings["fullscreen"]:
            pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            pygame.display.set_mode((1280, 720))
        
        # Store settings in game manager for persistence
        if hasattr(self.game_manager, 'settings'):
            self.game_manager.settings.update(self.settings)
        else:
            self.game_manager.settings = self.settings.copy()
        
        print("Settings applied successfully")
