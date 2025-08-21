"""
Save/Load Game Scene Module
Interface for managing saved games with detailed information
"""
import pygame
from datetime import datetime
from game.ui.scene import Scene
from game.core.game_state import GameState

class SaveLoadScene(Scene):
    """
    Scene for saving and loading games with preview information
    """
    def __init__(self, game_manager):
        """Initialize the save/load scene"""
        super().__init__(game_manager)
        self.buttons = []
        self.hover_button = None
        self.mode = "load"  # "save" or "load"
        self.selected_save = None
        self.save_list = []
        self.scroll_offset = 0
        self.new_save_name = ""
        self.typing_new_name = False
        
        # Background color
        self.bg_color = (30, 30, 50)
        
        # Layout constants
        self.save_slot_height = 80
        self.visible_slots = 6
        
    def set_mode(self, mode: str):
        """Set the scene mode (save or load)"""
        self.mode = mode
        self._refresh_save_list()
    
    def enter(self):
        """Called when entering the save/load scene"""
        self.hover_button = None
        self.selected_save = None
        self.scroll_offset = 0
        self.typing_new_name = False
        self.new_save_name = ""
        self._refresh_save_list()
    
    def _refresh_save_list(self):
        """Refresh the list of available saves"""
        self.save_list = self.game_manager.save_system.get_save_list()
    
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
            elif event.button == 4:  # Mouse wheel up
                self._scroll(-1)
            elif event.button == 5:  # Mouse wheel down
                self._scroll(1)
        
        elif event.type == pygame.KEYDOWN:
            if self.typing_new_name:
                self._handle_text_input(event)
            else:
                if event.key == pygame.K_ESCAPE:
                    # Return to main menu
                    self.game_manager.change_state(GameState.MAIN_MENU)
                elif event.key == pygame.K_UP:
                    self._navigate_saves(-1)
                elif event.key == pygame.K_DOWN:
                    self._navigate_saves(1)
                elif event.key == pygame.K_RETURN:
                    if self.mode == "load" and self.selected_save:
                        self._load_selected_save()
                    elif self.mode == "save":
                        self._start_new_save()
                elif event.key == pygame.K_DELETE:
                    if self.selected_save:
                        self._delete_selected_save()
    
    def update(self):
        """Update the save/load scene"""
        pass
    
    def render(self, screen):
        """Render the save/load scene"""
        # Fill the background
        screen.fill(self.bg_color)
        
        screen_width, screen_height = screen.get_size()
        
        # Draw title
        title_text = "LOAD GAME" if self.mode == "load" else "SAVE GAME"
        title_pos = (screen_width // 2, 60)
        self.draw_text(screen, title_text, title_pos, "large", (255, 255, 255), True)
        
        # Reset buttons list
        self.buttons = []
        
        # Draw save slots
        self._draw_save_slots(screen)
        
        # Draw action buttons
        self._draw_action_buttons(screen)
        
        # Draw instructions
        self._draw_instructions(screen)
        
        # Draw new save input if typing
        if self.typing_new_name:
            self._draw_name_input(screen)
    
    def _draw_save_slots(self, screen):
        """Draw the list of save slots"""
        screen_width, screen_height = screen.get_size()
        
        # Define scroll area
        list_x = 50
        list_y = 120
        list_width = screen_width - 100
        list_height = self.visible_slots * self.save_slot_height
        
        # Draw background
        list_rect = pygame.Rect(list_x, list_y, list_width, list_height)
        pygame.draw.rect(screen, (40, 40, 60), list_rect)
        pygame.draw.rect(screen, (100, 100, 120), list_rect, 2)
        
        # Calculate visible saves
        start_index = self.scroll_offset
        end_index = min(start_index + self.visible_slots, len(self.save_list))
        
        for i in range(start_index, end_index):
            save_info = self.save_list[i]
            slot_index = i - start_index
            slot_y = list_y + slot_index * self.save_slot_height
            
            # Draw save slot
            self._draw_save_slot(screen, save_info, list_x, slot_y, list_width, i)
        
        # Draw scrollbar if needed
        if len(self.save_list) > self.visible_slots:
            self._draw_scrollbar(screen, list_x + list_width - 20, list_y, 20, list_height)
    
    def _draw_save_slot(self, screen, save_info, x, y, width, index):
        """Draw individual save slot"""
        slot_height = self.save_slot_height - 5
        
        # Determine slot colors
        is_selected = (index == self.selected_save)
        is_hovered = (self.hover_button == f"save_{index}")
        
        if is_selected:
            bg_color = (80, 120, 160)
            border_color = (255, 255, 255)
            text_color = (255, 255, 255)
        elif is_hovered:
            bg_color = (60, 90, 120)
            border_color = (200, 200, 200)
            text_color = (255, 255, 255)
        else:
            bg_color = (50, 50, 70)
            border_color = (100, 100, 120)
            text_color = (220, 220, 220)
        
        # Draw slot background
        slot_rect = pygame.Rect(x + 5, y, width - 10, slot_height)
        pygame.draw.rect(screen, bg_color, slot_rect)
        pygame.draw.rect(screen, border_color, slot_rect, 2 if is_selected else 1)
        
        # Add to buttons for clicking
        self.buttons.append({"id": f"save_{index}", "rect": slot_rect})
        
        # Draw save information
        info_x = x + 15
        info_y = y + 10
        
        # Save name
        save_name = save_info.get("save_name", "Unknown Save")
        self.draw_text(screen, save_name, (info_x, info_y), "medium", text_color)
        
        # Timestamp
        timestamp = save_info.get("timestamp", "")
        if timestamp:
            try:
                dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                time_str = dt.strftime("%Y-%m-%d %H:%M")
            except:
                time_str = timestamp[:16]  # Fallback
        else:
            time_str = "Unknown time"
        
        self.draw_text(screen, time_str, (info_x, info_y + 25), "small", 
                      tuple(int(c * 0.8) for c in text_color))
        
        # Additional info
        level = save_info.get("player_level", 1)
        missions = save_info.get("missions_completed", 0)
        difficulty = save_info.get("difficulty", "Unknown")
        
        info_text = f"Level {level} | {missions} missions | {difficulty.title()}"
        self.draw_text(screen, info_text, (info_x, info_y + 45), "small", 
                      tuple(int(c * 0.7) for c in text_color))
        
        # File size and type
        file_size = save_info.get("file_size", 0)
        save_type = save_info.get("save_type", "manual")
        size_kb = file_size // 1024
        
        meta_text = f"{save_type.title()} | {size_kb}KB"
        self.draw_text(screen, meta_text, (x + width - 150, info_y + 25), "small", 
                      tuple(int(c * 0.6) for c in text_color))
    
    def _draw_scrollbar(self, screen, x, y, width, height):
        """Draw scrollbar for save list"""
        if len(self.save_list) <= self.visible_slots:
            return
        
        # Background
        pygame.draw.rect(screen, (60, 60, 80), (x, y, width, height))
        
        # Calculate thumb position and size
        thumb_height = max(20, int(height * self.visible_slots / len(self.save_list)))
        thumb_y = y + int((height - thumb_height) * self.scroll_offset / 
                         max(1, len(self.save_list) - self.visible_slots))
        
        # Thumb
        pygame.draw.rect(screen, (120, 120, 140), (x + 2, thumb_y, width - 4, thumb_height))
    
    def _draw_action_buttons(self, screen):
        """Draw action buttons"""
        screen_width, screen_height = screen.get_size()
        
        button_y = screen_height - 100
        button_width = 120
        button_height = 40
        
        if self.mode == "load":
            # Load button
            load_rect = self.draw_button(
                screen, "LOAD GAME",
                (screen_width // 2 - 150, button_y),
                (button_width, button_height),
                hover=self.hover_button == "load",
                centered=True,
                bg_color=(100, 150, 100) if self.selected_save is not None else (60, 60, 60)
            )
            self.buttons.append({"id": "load", "rect": load_rect})
            
            # Delete button
            delete_rect = self.draw_button(
                screen, "DELETE",
                (screen_width // 2, button_y),
                (button_width, button_height),
                hover=self.hover_button == "delete",
                centered=True,
                bg_color=(150, 100, 100) if self.selected_save is not None else (60, 60, 60)
            )
            self.buttons.append({"id": "delete", "rect": delete_rect})
        
        else:  # save mode
            # New save button
            new_save_rect = self.draw_button(
                screen, "NEW SAVE",
                (screen_width // 2 - 80, button_y),
                (button_width, button_height),
                hover=self.hover_button == "new_save",
                centered=True,
                bg_color=(100, 150, 100)
            )
            self.buttons.append({"id": "new_save", "rect": new_save_rect})
            
            # Overwrite button
            overwrite_rect = self.draw_button(
                screen, "OVERWRITE",
                (screen_width // 2 + 80, button_y),
                (button_width, button_height),
                hover=self.hover_button == "overwrite",
                centered=True,
                bg_color=(150, 150, 100) if self.selected_save is not None else (60, 60, 60)
            )
            self.buttons.append({"id": "overwrite", "rect": overwrite_rect})
        
        # Back button
        back_rect = self.draw_button(
            screen, "BACK",
            (screen_width // 2 + 150, button_y),
            (button_width, button_height),
            hover=self.hover_button == "back",
            centered=True,
            bg_color=(100, 100, 150)
        )
        self.buttons.append({"id": "back", "rect": back_rect})
    
    def _draw_instructions(self, screen):
        """Draw control instructions"""
        screen_width, screen_height = screen.get_size()
        
        instructions = []
        if self.mode == "load":
            instructions = [
                "↑↓ Navigate | ENTER Load | DEL Delete | ESC Back"
            ]
        else:
            instructions = [
                "↑↓ Navigate | ENTER New Save | ESC Back"
            ]
        
        y_pos = screen_height - 40
        for instruction in instructions:
            self.draw_text(screen, instruction, (screen_width // 2, y_pos), 
                          "small", (150, 150, 150), True)
            y_pos += 20
    
    def _draw_name_input(self, screen):
        """Draw new save name input overlay"""
        screen_width, screen_height = screen.get_size()
        
        # Overlay background
        overlay = pygame.Surface((screen_width, screen_height))
        overlay.set_alpha(128)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))
        
        # Input dialog
        dialog_width = 400
        dialog_height = 200
        dialog_x = (screen_width - dialog_width) // 2
        dialog_y = (screen_height - dialog_height) // 2
        
        dialog_rect = pygame.Rect(dialog_x, dialog_y, dialog_width, dialog_height)
        pygame.draw.rect(screen, (60, 60, 80), dialog_rect)
        pygame.draw.rect(screen, (200, 200, 200), dialog_rect, 3)
        
        # Title
        self.draw_text(screen, "ENTER SAVE NAME", (screen_width // 2, dialog_y + 30), 
                      "medium", (255, 255, 255), True)
        
        # Input field
        input_rect = pygame.Rect(dialog_x + 20, dialog_y + 70, dialog_width - 40, 40)
        pygame.draw.rect(screen, (40, 40, 60), input_rect)
        pygame.draw.rect(screen, (255, 255, 255), input_rect, 2)
        
        # Input text
        display_text = self.new_save_name + "_"  # Cursor
        self.draw_text(screen, display_text, (input_rect.left + 10, input_rect.centery), 
                      "medium", (255, 255, 255))
        
        # Buttons
        confirm_rect = self.draw_button(
            screen, "CONFIRM",
            (dialog_x + dialog_width // 2 - 60, dialog_y + 140),
            (100, 30),
            hover=self.hover_button == "confirm_name",
            centered=True,
            bg_color=(100, 150, 100)
        )
        self.buttons.append({"id": "confirm_name", "rect": confirm_rect})
        
        cancel_rect = self.draw_button(
            screen, "CANCEL",
            (dialog_x + dialog_width // 2 + 60, dialog_y + 140),
            (100, 30),
            hover=self.hover_button == "cancel_name",
            centered=True,
            bg_color=(150, 100, 100)
        )
        self.buttons.append({"id": "cancel_name", "rect": cancel_rect})
    
    def _handle_button_click(self, button_id):
        """Handle button clicks"""
        if button_id.startswith("save_"):
            # Save slot clicked
            index = int(button_id.split("_")[1])
            self.selected_save = index
            self.game_manager.audio_system.play_ui_sound("button_click")
        
        elif button_id == "load":
            self._load_selected_save()
        
        elif button_id == "delete":
            self._delete_selected_save()
        
        elif button_id == "new_save":
            self._start_new_save()
        
        elif button_id == "overwrite":
            self._overwrite_selected_save()
        
        elif button_id == "back":
            self.game_manager.change_state(GameState.MAIN_MENU)
        
        elif button_id == "confirm_name":
            self._confirm_new_save()
        
        elif button_id == "cancel_name":
            self._cancel_new_save()
    
    def _scroll(self, direction):
        """Scroll the save list"""
        max_scroll = max(0, len(self.save_list) - self.visible_slots)
        self.scroll_offset = max(0, min(max_scroll, self.scroll_offset + direction))
    
    def _navigate_saves(self, direction):
        """Navigate save selection with keyboard"""
        if not self.save_list:
            return
        
        if self.selected_save is None:
            self.selected_save = 0
        else:
            self.selected_save = max(0, min(len(self.save_list) - 1, 
                                          self.selected_save + direction))
        
        # Auto-scroll to keep selection visible
        if self.selected_save < self.scroll_offset:
            self.scroll_offset = self.selected_save
        elif self.selected_save >= self.scroll_offset + self.visible_slots:
            self.scroll_offset = self.selected_save - self.visible_slots + 1
        
        self.game_manager.audio_system.play_ui_sound("button_hover")
    
    def _load_selected_save(self):
        """Load the selected save"""
        if self.selected_save is not None and self.selected_save < len(self.save_list):
            save_info = self.save_list[self.selected_save]
            save_name = save_info["save_name"]
            
            success = self.game_manager.load_game(save_name)
            if success:
                # Game will automatically change scenes based on loaded state
                pass
            else:
                print(f"Failed to load save: {save_name}")
    
    def _delete_selected_save(self):
        """Delete the selected save"""
        if self.selected_save is not None and self.selected_save < len(self.save_list):
            save_info = self.save_list[self.selected_save]
            save_name = save_info["save_name"]
            
            success = self.game_manager.save_system.delete_save(save_name)
            if success:
                self._refresh_save_list()
                self.selected_save = None
                self.game_manager.audio_system.play_ui_sound("delete_success")
            else:
                print(f"Failed to delete save: {save_name}")
    
    def _start_new_save(self):
        """Start creating a new save"""
        self.typing_new_name = True
        self.new_save_name = f"Save_{len(self.save_list) + 1}"
    
    def _overwrite_selected_save(self):
        """Overwrite the selected save"""
        if self.selected_save is not None and self.selected_save < len(self.save_list):
            save_info = self.save_list[self.selected_save]
            save_name = save_info["save_name"]
            
            success = self.game_manager.save_game(save_name)
            if success:
                self._refresh_save_list()
                self.game_manager.audio_system.play_ui_sound("save_success")
    
    def _confirm_new_save(self):
        """Confirm and create new save"""
        if self.new_save_name.strip():
            success = self.game_manager.save_game(self.new_save_name.strip())
            if success:
                self._refresh_save_list()
                self.game_manager.audio_system.play_ui_sound("save_success")
        
        self._cancel_new_save()
    
    def _cancel_new_save(self):
        """Cancel new save creation"""
        self.typing_new_name = False
        self.new_save_name = ""
    
    def _handle_text_input(self, event):
        """Handle text input for save name"""
        if event.key == pygame.K_RETURN:
            self._confirm_new_save()
        elif event.key == pygame.K_ESCAPE:
            self._cancel_new_save()
        elif event.key == pygame.K_BACKSPACE:
            self.new_save_name = self.new_save_name[:-1]
        else:
            # Add character if printable and within limit
            if event.unicode.isprintable() and len(self.new_save_name) < 30:
                self.new_save_name += event.unicode
