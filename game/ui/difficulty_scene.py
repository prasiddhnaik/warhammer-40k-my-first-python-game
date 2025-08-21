"""
Difficulty Selection Scene Module
Enhanced difficulty selection with detailed descriptions and recommendations
"""
import pygame
from game.ui.scene import Scene
from game.core.game_state import GameState

class DifficultyScene(Scene):
    """
    Enhanced difficulty selection scene with detailed information and rewards
    """
    def __init__(self, game_manager):
        """Initialize the difficulty scene"""
        super().__init__(game_manager)
        self.buttons = []
        self.hover_button = None
        self.selected_difficulty = "normal"  # Default selection
        
        # Background color - dark imperial theme
        self.bg_color = (25, 25, 45)
        
        # Difficulty definitions with comprehensive details
        self.difficulties = {
            "recruit": {
                "name": "RECRUIT",
                "subtitle": "New to the Imperium",
                "description": [
                    "• Player units have +25% health and damage",
                    "• Enemy AI uses basic tactics",
                    "• Extended turn limits on timed missions",
                    "• Additional healing items available",
                    "• Simplified objectives and clear guidance"
                ],
                "recommendation": "Perfect for new commanders learning the art of war",
                "rewards": [
                    "Basic campaign completion achievements",
                    "Unlocks intermediate difficulty"
                ],
                "enemy_modifier": 0.75,
                "player_modifier": 1.25,
                "color": (100, 150, 100)
            },
            "trooper": {
                "name": "TROOPER", 
                "subtitle": "Standard Imperial Service",
                "description": [
                    "• Balanced gameplay experience",
                    "• Standard enemy AI behavior",
                    "• Normal mission parameters",
                    "• Fair resource distribution",
                    "• Classic Warhammer 40k experience"
                ],
                "recommendation": "Recommended for most players - the intended experience",
                "rewards": [
                    "Standard campaign achievements",
                    "Unlocks all difficulty modes",
                    "Access to veteran campaigns"
                ],
                "enemy_modifier": 1.0,
                "player_modifier": 1.0,
                "color": (150, 150, 100)
            },
            "veteran": {
                "name": "VETERAN",
                "subtitle": "Seasoned Warrior",
                "description": [
                    "• Enemy units have enhanced stats",
                    "• Improved AI tactical behavior",
                    "• Reduced healing opportunities",
                    "• Tighter mission time constraints",
                    "• Additional secondary objectives"
                ],
                "recommendation": "For experienced commanders seeking greater challenge",
                "rewards": [
                    "Veteran achievement badges",
                    "Exclusive veteran-only units",
                    "Enhanced campaign rewards",
                    "Unlocks hero difficulty"
                ],
                "enemy_modifier": 1.3,
                "player_modifier": 0.9,
                "color": (150, 100, 150)
            },
            "hero": {
                "name": "HERO",
                "subtitle": "Legendary Commander", 
                "description": [
                    "• Significantly enhanced enemy capabilities",
                    "• Advanced AI with coordinated attacks",
                    "• Limited saves and resources",
                    "• Brutal mission conditions",
                    "• Permadeath consequences possible"
                ],
                "recommendation": "Only for the most skilled Imperial commanders",
                "rewards": [
                    "Legendary hero achievements",
                    "Unique hero-only equipment",
                    "Special campaign epilogue",
                    "Bragging rights across the Imperium"
                ],
                "enemy_modifier": 1.6,
                "player_modifier": 0.8,
                "color": (200, 100, 100)
            },
            "emperor": {
                "name": "EMPEROR'S CHOSEN",
                "subtitle": "Primarch-Level Mastery",
                "description": [
                    "• Maximum enemy enhancement (+100%)",
                    "• Elite AI with perfect coordination",
                    "• Minimal resources and harsh penalties",
                    "• Extreme mission requirements",
                    "• One life only - true permadeath",
                    "• The ultimate test of skill"
                ],
                "recommendation": "Reserved for the Emperor's finest champions",
                "rewards": [
                    "Emperor's Chosen title",
                    "Exclusive golden equipment skins", 
                    "Special ending cutscene",
                    "Permanent leaderboard recognition",
                    "Unlocks New Game+ mode"
                ],
                "enemy_modifier": 2.0,
                "player_modifier": 0.7,
                "color": (255, 215, 0)  # Gold
            }
        }
        
        # Animation and effects
        self.title_pulse = 0
        self.description_scroll = 0
        self.transition_timer = 0
        
        # Recommendation system
        self.show_recommendation = True
        
    def enter(self):
        """Called when entering the difficulty scene"""
        self.hover_button = None
        self.selected_difficulty = "trooper"  # Default to normal
        self.title_pulse = 0
        
        # Play appropriate music
        self.game_manager.audio_system.play_music("difficulty_selection", loop=True)
        
    def handle_event(self, event):
        """Handle pygame events"""
        if event.type == pygame.MOUSEMOTION:
            # Check for button hover
            mouse_pos = pygame.mouse.get_pos()
            old_hover = self.hover_button
            self.hover_button = None
            
            for button_info in self.buttons:
                if self.is_point_inside_rect(mouse_pos, button_info["rect"]):
                    self.hover_button = button_info["id"]
                    break
            
            # Play hover sound on new hover
            if self.hover_button != old_hover and self.hover_button:
                self.game_manager.audio_system.play_ui_sound("button_hover")
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left mouse button
                mouse_pos = pygame.mouse.get_pos()
                for button_info in self.buttons:
                    if self.is_point_inside_rect(mouse_pos, button_info["rect"]):
                        self._handle_button_click(button_info["id"])
                        break
        
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                # Return to main menu
                self.game_manager.change_state(GameState.MAIN_MENU)
            elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                # Confirm current selection
                self._confirm_difficulty()
            elif event.key == pygame.K_UP:
                # Navigate up
                self._navigate_difficulty(-1)
            elif event.key == pygame.K_DOWN:
                # Navigate down
                self._navigate_difficulty(1)
    
    def update(self):
        """Update the difficulty scene"""
        # Update title pulse animation
        self.title_pulse += 0.05
        
        # Update transition timer
        if self.transition_timer > 0:
            self.transition_timer -= 1
            if self.transition_timer <= 0:
                self._proceed_to_missions()
    
    def render(self, screen):
        """Render the difficulty scene"""
        # Fill the background
        screen.fill(self.bg_color)
        
        screen_width, screen_height = screen.get_size()
        
        # Draw animated title
        import math
        pulse_intensity = 1.0 + 0.1 * math.sin(self.title_pulse)
        title_color = tuple(int(c * pulse_intensity) for c in (220, 180, 60))
        
        title_pos = (screen_width // 2, 80)
        self.draw_text(screen, "SELECT DIFFICULTY", title_pos, "large", title_color, True)
        
        # Draw subtitle
        subtitle_pos = (screen_width // 2, 120)
        self.draw_text(screen, "Choose your level of challenge", subtitle_pos, "medium", 
                      (180, 180, 180), True)
        
        # Reset buttons list
        self.buttons = []
        
        # Draw difficulty options
        self._draw_difficulty_options(screen)
        
        # Draw detailed information panel
        self._draw_info_panel(screen)
        
        # Draw navigation instructions
        self._draw_instructions(screen)
        
        # Draw transition effect if active
        if self.transition_timer > 0:
            self._draw_transition_effect(screen)
    
    def _draw_difficulty_options(self, screen):
        """Draw the difficulty selection buttons"""
        screen_width, screen_height = screen.get_size()
        
        # Calculate layout
        button_width = 250
        button_height = 60
        button_spacing = 15
        total_height = len(self.difficulties) * (button_height + button_spacing) - button_spacing
        start_y = (screen_height - total_height) // 2 - 50
        
        for i, (key, difficulty) in enumerate(self.difficulties.items()):
            button_y = start_y + i * (button_height + button_spacing)
            button_x = 150  # Left side of screen
            
            # Determine button state and colors
            is_selected = (key == self.selected_difficulty)
            is_hovered = (self.hover_button == key)
            
            if is_selected:
                bg_color = difficulty["color"]
                border_color = (255, 255, 255)
                border_width = 3
                text_color = (255, 255, 255)
            elif is_hovered:
                bg_color = tuple(int(c * 0.8) for c in difficulty["color"])
                border_color = difficulty["color"]
                border_width = 2
                text_color = (255, 255, 255)
            else:
                bg_color = (60, 60, 80)
                border_color = (100, 100, 120)
                border_width = 1
                text_color = (200, 200, 200)
            
            # Draw button background
            button_rect = pygame.Rect(button_x, button_y, button_width, button_height)
            pygame.draw.rect(screen, bg_color, button_rect)
            pygame.draw.rect(screen, border_color, button_rect, border_width)
            
            # Draw difficulty name
            name_pos = (button_x + button_width // 2, button_y + 20)
            self.draw_text(screen, difficulty["name"], name_pos, "medium", text_color, True)
            
            # Draw subtitle
            subtitle_pos = (button_x + button_width // 2, button_y + 45)
            self.draw_text(screen, difficulty["subtitle"], subtitle_pos, "small", 
                          tuple(int(c * 0.8) for c in text_color), True)
            
            # Add to clickable buttons
            self.buttons.append({"id": key, "rect": button_rect})
        
        # Draw confirm button
        confirm_y = start_y + len(self.difficulties) * (button_height + button_spacing) + 30
        confirm_rect = self.draw_button(
            screen, "CONFIRM SELECTION",
            (button_x + button_width // 2, confirm_y),
            (button_width, 50),
            hover=self.hover_button == "confirm",
            centered=True,
            bg_color=(100, 150, 100)
        )
        self.buttons.append({"id": "confirm", "rect": confirm_rect})
    
    def _draw_info_panel(self, screen):
        """Draw detailed information about selected difficulty"""
        screen_width, screen_height = screen.get_size()
        
        if self.selected_difficulty not in self.difficulties:
            return
        
        difficulty = self.difficulties[self.selected_difficulty]
        
        # Panel dimensions and position
        panel_x = 450
        panel_y = 180
        panel_width = screen_width - panel_x - 50
        panel_height = screen_height - panel_y - 100
        
        # Draw panel background
        panel_rect = pygame.Rect(panel_x, panel_y, panel_width, panel_height)
        pygame.draw.rect(screen, (40, 40, 60), panel_rect)
        pygame.draw.rect(screen, difficulty["color"], panel_rect, 3)
        
        # Content position
        content_x = panel_x + 20
        content_y = panel_y + 20
        line_height = 25
        current_y = content_y
        
        # Draw difficulty name and subtitle
        self.draw_text(screen, difficulty["name"], (content_x, current_y), "large", 
                      difficulty["color"])
        current_y += 35
        
        self.draw_text(screen, difficulty["subtitle"], (content_x, current_y), "medium", 
                      (200, 200, 200))
        current_y += 40
        
        # Draw description
        self.draw_text(screen, "CHALLENGE DETAILS:", (content_x, current_y), "medium", 
                      (255, 255, 255))
        current_y += 30
        
        for desc_line in difficulty["description"]:
            self.draw_text(screen, desc_line, (content_x + 10, current_y), "small", 
                          (220, 220, 220))
            current_y += line_height
        
        current_y += 15
        
        # Draw recommendation
        if self.show_recommendation:
            self.draw_text(screen, "RECOMMENDATION:", (content_x, current_y), "medium", 
                          (255, 255, 100))
            current_y += 30
            
            # Word wrap the recommendation
            recommendation_words = difficulty["recommendation"].split()
            line = ""
            for word in recommendation_words:
                test_line = line + word + " "
                if len(test_line) > 60:  # Approximate character limit
                    if line:
                        self.draw_text(screen, line.strip(), (content_x + 10, current_y), 
                                      "small", (255, 255, 150))
                        current_y += line_height
                        line = word + " "
                    else:
                        line = test_line
                else:
                    line = test_line
            
            if line:
                self.draw_text(screen, line.strip(), (content_x + 10, current_y), "small", 
                              (255, 255, 150))
                current_y += 30
        
        # Draw rewards
        self.draw_text(screen, "REWARDS & UNLOCKS:", (content_x, current_y), "medium", 
                      (100, 255, 100))
        current_y += 30
        
        for reward in difficulty["rewards"]:
            self.draw_text(screen, f"• {reward}", (content_x + 10, current_y), "small", 
                          (150, 255, 150))
            current_y += line_height
        
        # Draw stat modifiers
        current_y += 15
        self.draw_text(screen, "GAMEPLAY MODIFIERS:", (content_x, current_y), "medium", 
                      (255, 150, 150))
        current_y += 30
        
        enemy_percent = int((difficulty["enemy_modifier"] - 1.0) * 100)
        player_percent = int((difficulty["player_modifier"] - 1.0) * 100)
        
        enemy_text = f"Enemy Strength: {enemy_percent:+d}%"
        player_text = f"Player Strength: {player_percent:+d}%"
        
        self.draw_text(screen, enemy_text, (content_x + 10, current_y), "small", 
                      (255, 200, 200))
        current_y += line_height
        
        self.draw_text(screen, player_text, (content_x + 10, current_y), "small", 
                      (200, 255, 200))
    
    def _draw_instructions(self, screen):
        """Draw control instructions"""
        screen_width, screen_height = screen.get_size()
        
        instructions = [
            "↑↓ Navigate  |  ENTER/SPACE Confirm  |  ESC Return to Menu",
            "Mouse: Click to select and confirm"
        ]
        
        y_start = screen_height - 60
        for i, instruction in enumerate(instructions):
            self.draw_text(screen, instruction, (screen_width // 2, y_start + i * 20), 
                          "small", (150, 150, 150), True)
    
    def _draw_transition_effect(self, screen):
        """Draw transition effect when difficulty is confirmed"""
        screen_width, screen_height = screen.get_size()
        
        # Fade overlay
        alpha = int(255 * (30 - self.transition_timer) / 30.0)
        overlay = pygame.Surface((screen_width, screen_height))
        overlay.set_alpha(alpha)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))
        
        # Confirmation text
        if self.transition_timer > 15:
            difficulty_name = self.difficulties[self.selected_difficulty]["name"]
            confirm_text = f"DIFFICULTY SET: {difficulty_name}"
            self.draw_text(screen, confirm_text, (screen_width // 2, screen_height // 2), 
                          "large", (255, 255, 255), True)
    
    def _handle_button_click(self, button_id):
        """Handle button clicks"""
        if button_id == "confirm":
            self._confirm_difficulty()
        elif button_id in self.difficulties:
            self.selected_difficulty = button_id
            self.game_manager.audio_system.play_ui_sound("button_click")
    
    def _navigate_difficulty(self, direction):
        """Navigate difficulty selection with keyboard"""
        difficulties_list = list(self.difficulties.keys())
        current_index = difficulties_list.index(self.selected_difficulty)
        new_index = (current_index + direction) % len(difficulties_list)
        self.selected_difficulty = difficulties_list[new_index]
        self.game_manager.audio_system.play_ui_sound("button_hover")
    
    def _confirm_difficulty(self):
        """Confirm the selected difficulty and proceed"""
        # Store difficulty in game manager
        self.game_manager.player_data["difficulty"] = self.selected_difficulty
        self.game_manager.player_data["difficulty_modifiers"] = self.difficulties[self.selected_difficulty]
        
        # Play confirmation sound
        self.game_manager.audio_system.play_ui_sound("difficulty_confirmed")
        
        # Start transition
        self.transition_timer = 30
        
    def _proceed_to_missions(self):
        """Proceed to mission selection"""
        # Apply difficulty settings to game systems
        difficulty_data = self.difficulties[self.selected_difficulty]
        
        # Store in game manager for use by other systems
        self.game_manager.settings["difficulty"] = self.selected_difficulty
        self.game_manager.settings["enemy_modifier"] = difficulty_data["enemy_modifier"]
        self.game_manager.settings["player_modifier"] = difficulty_data["player_modifier"]
        
        # Change to mission select
        self.game_manager.change_state(GameState.MISSION_SELECT)
        
        print(f"Difficulty set to: {difficulty_data['name']} ({self.selected_difficulty})")
        print(f"Enemy modifier: {difficulty_data['enemy_modifier']}")
        print(f"Player modifier: {difficulty_data['player_modifier']}")
