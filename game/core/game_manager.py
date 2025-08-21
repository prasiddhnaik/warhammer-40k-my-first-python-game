"""
Game Manager Module
Handles game states, scenes, and resources
"""
import pygame
import time
from enum import Enum, auto
from game.core.game_state import GameState
from game.core.resource_manager import ResourceManager
from game.core.unit_loader import UnitLoader
from game.core.audio_system import AudioSystem
from game.core.visual_effects import VisualEffectsManager
from game.core.save_system import SaveSystem
from game.core.abilities_system import AbilitySystem
from game.core.enhanced_ai import TacticalAI
from game.ui.menu_scene import MenuScene
from game.ui.difficulty_scene import DifficultyScene
from game.ui.save_load_scene import SaveLoadScene
from game.ui.battle_scene import BattleScene
from game.ui.mission_scene import MissionScene
from game.ui.customization_scene import CustomizationScene
from game.ui.options_scene import OptionsScene

class GameManager:
    """
    Manages the overall game state, scene transitions, and resources
    """
    def __init__(self, screen):
        """Initialize the game manager"""
        self.screen = screen
        self.current_state = GameState.MAIN_MENU
        
        # Initialize core systems
        self.resource_manager = ResourceManager()
        self.unit_loader = UnitLoader()
        self.audio_system = AudioSystem()
        self.visual_effects = VisualEffectsManager()
        self.save_system = SaveSystem()
        self.ability_system = AbilitySystem()
        self.ai_system = TacticalAI()
        
        # Game timing
        self.start_time = time.time()
        self.playtime = 0
        self.delta_time = 0
        self.last_frame_time = time.time()
        
        # Auto-save timer
        self.auto_save_interval = 300  # 5 minutes
        self.last_auto_save = time.time()
        
        # Check if images exist in the assets folders
        self.has_sprites = self._check_for_sprites()
        
        # Preload assets if sprites exist
        if self.has_sprites:
            self.resource_manager.preload_assets()
            
        # Initialize scenes
        self.scenes = {
            GameState.MAIN_MENU: MenuScene(self),
            GameState.DIFFICULTY_SELECT: DifficultyScene(self),
            GameState.SAVE_LOAD: SaveLoadScene(self),
            GameState.MISSION_SELECT: MissionScene(self),
            GameState.BATTLE: BattleScene(self),
            GameState.CUSTOMIZATION: CustomizationScene(self),
            GameState.OPTIONS: OptionsScene(self),
            # Additional scenes will be added later
        }
        
        # Game settings (will be loaded from save system)
        self.settings = {
            "master_volume": 0.7,
            "music_volume": 0.5,
            "sfx_volume": 0.8,
            "fullscreen": False,
            "difficulty": "normal",
            "auto_save": True
        }
        
        # Game data
        self.player_data = {
            "name": "Space Marine Commander",
            "level": 1,
            "units": [],
            "missions_completed": [],
            "inventory": []
        }
        
        # Battle result state
        self.last_battle_result = None  # "victory" or "defeat"
        
        # Initialize the current scene
        self.scenes[self.current_state].enter()
        
    def _check_for_sprites(self):
        """Check if sprite images exist in the assets folders"""
        import os
        
        # Check for unit sprites
        units_dir = os.path.join("game", "assets", "images", "units")
        if os.path.exists(units_dir):
            for faction in os.listdir(units_dir):
                faction_dir = os.path.join(units_dir, faction)
                if os.path.isdir(faction_dir):
                    for filename in os.listdir(faction_dir):
                        if filename.endswith(".png") or filename.endswith(".jpg"):
                            # Found at least one sprite
                            return True
        
        # If we get here, no sprites were found
        return False
    
    def change_state(self, new_state):
        """Change the current game state"""
        if new_state in self.scenes:
            self.current_state = new_state
            self.scenes[self.current_state].enter()
        else:
            print(f"Warning: Attempted to change to non-existent state {new_state}")
    
    def handle_event(self, event):
        """Handle pygame events"""
        # Handle custom game events
        if event.type == pygame.USEREVENT:
            if hasattr(event, 'action'):
                if event.action == 'victory':
                    self.last_battle_result = 'victory'
                    self.change_state(GameState.MISSION_SELECT)
                    return
                elif event.action == 'defeat':
                    self.last_battle_result = 'defeat'
                    self.change_state(GameState.MISSION_SELECT)
                    return
        
        # Pass the event to the current scene
        self.scenes[self.current_state].handle_event(event)
    
    def update(self):
        """Update the current scene and all systems"""
        # Calculate delta time
        current_time = time.time()
        self.delta_time = current_time - self.last_frame_time
        self.last_frame_time = current_time
        
        # Update playtime
        self.playtime = current_time - self.start_time
        
        # Update systems
        self.visual_effects.update(self.delta_time)
        
        # Handle auto-save
        if (self.settings.get("auto_save", True) and 
            current_time - self.last_auto_save > self.auto_save_interval):
            self._perform_auto_save()
            self.last_auto_save = current_time
        
        # Update current scene
        self.scenes[self.current_state].update()
    
    def render(self):
        """Render the current scene and visual effects"""
        # Apply screen shake if active
        shake_offset = self.visual_effects.get_screen_offset()
        
        # Render current scene
        if shake_offset != (0, 0):
            # Create a temporary surface for shake effect
            temp_surface = pygame.Surface(self.screen.get_size())
            self.scenes[self.current_state].render(temp_surface)
            self.screen.blit(temp_surface, shake_offset)
        else:
            self.scenes[self.current_state].render(self.screen)
        
        # Render visual effects on top
        self.visual_effects.draw(self.screen)
    
    def save_game(self, save_name: str = None):
        """Save the current game state"""
        if not save_name:
            save_name = f"manual_save_{int(time.time())}"
        
        success = self.save_system.save_game(self, save_name, "manual")
        if success:
            self.audio_system.play_ui_sound("save_success")
            print(f"Game saved: {save_name}")
        else:
            print("Failed to save game")
        return success
    
    def load_game(self, save_name: str):
        """Load a saved game"""
        success = self.save_system.load_game(save_name, self)
        if success:
            self.audio_system.play_ui_sound("load_success")
            print(f"Game loaded: {save_name}")
        else:
            print("Failed to load game")
        return success
    
    def _perform_auto_save(self):
        """Perform an automatic save"""
        if self.current_state not in [GameState.MAIN_MENU, GameState.OPTIONS]:
            self.save_system.auto_save(self)
    
    def quick_save(self, slot: int = 1):
        """Quick save to specified slot"""
        success = self.save_system.quick_save(self, slot)
        if success:
            self.audio_system.play_ui_sound("save_success")
        return success
    
    def quick_load(self, slot: int = 1):
        """Quick load from specified slot"""
        success = self.save_system.quick_load(self, slot)
        if success:
            self.audio_system.play_ui_sound("load_success")
        return success 