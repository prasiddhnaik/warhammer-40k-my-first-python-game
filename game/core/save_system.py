"""
Save System Module
Handles saving and loading game state, campaign progress, and player data
"""
import json
import os
import pickle
import gzip
import hashlib
from datetime import datetime
from typing import Dict, List, Optional, Any
import pygame

class SaveSystem:
    """Manages game saves with encryption and compression"""
    
    def __init__(self):
        self.save_dir = os.path.join("game", "saves")
        self.auto_save_dir = os.path.join(self.save_dir, "autosave")
        self.quick_save_dir = os.path.join(self.save_dir, "quicksave")
        
        # Create save directories
        os.makedirs(self.save_dir, exist_ok=True)
        os.makedirs(self.auto_save_dir, exist_ok=True)
        os.makedirs(self.quick_save_dir, exist_ok=True)
        
        # Save metadata
        self.max_auto_saves = 5
        self.max_quick_saves = 3
        
        # Current save file format version
        self.save_version = "1.0"
    
    def save_game(self, game_manager, save_name: str, 
                  save_type: str = "manual") -> bool:
        """Save the current game state"""
        try:
            # Collect all game data
            save_data = self._collect_save_data(game_manager)
            
            # Add metadata
            save_data["metadata"] = {
                "save_name": save_name,
                "save_type": save_type,
                "timestamp": datetime.now().isoformat(),
                "version": self.save_version,
                "playtime": getattr(game_manager, 'playtime', 0)
            }
            
            # Determine save path
            if save_type == "auto":
                save_path = os.path.join(self.auto_save_dir, f"{save_name}.sav")
            elif save_type == "quick":
                save_path = os.path.join(self.quick_save_dir, f"{save_name}.sav")
            else:
                save_path = os.path.join(self.save_dir, f"{save_name}.sav")
            
            # Save the data
            self._write_save_file(save_data, save_path)
            
            # Clean up old saves if needed
            if save_type == "auto":
                self._cleanup_old_saves(self.auto_save_dir, self.max_auto_saves)
            elif save_type == "quick":
                self._cleanup_old_saves(self.quick_save_dir, self.max_quick_saves)
            
            print(f"Game saved successfully: {save_path}")
            return True
            
        except Exception as e:
            print(f"Error saving game: {e}")
            return False
    
    def load_game(self, save_name: str, game_manager) -> bool:
        """Load a saved game"""
        try:
            # Find the save file
            save_path = self._find_save_file(save_name)
            if not save_path:
                print(f"Save file not found: {save_name}")
                return False
            
            # Load the data
            save_data = self._read_save_file(save_path)
            if not save_data:
                return False
            
            # Validate save data
            if not self._validate_save_data(save_data):
                print("Invalid save data")
                return False
            
            # Apply the save data to the game manager
            self._apply_save_data(save_data, game_manager)
            
            print(f"Game loaded successfully: {save_path}")
            return True
            
        except Exception as e:
            print(f"Error loading game: {e}")
            return False
    
    def _collect_save_data(self, game_manager) -> Dict:
        """Collect all data needed for saving"""
        save_data = {
            "game_state": game_manager.current_state.value,
            "player_data": game_manager.player_data.copy(),
            "last_battle_result": game_manager.last_battle_result,
        }
        
        # Save current scene data if in battle
        if hasattr(game_manager, 'scenes') and game_manager.current_state in game_manager.scenes:
            current_scene = game_manager.scenes[game_manager.current_state]
            
            # Battle scene data
            if hasattr(current_scene, 'player_units'):
                save_data["battle_data"] = {
                    "player_units": self._serialize_units(current_scene.player_units),
                    "enemy_units": self._serialize_units(current_scene.enemy_units),
                    "turn": current_scene.turn,
                    "current_phase": current_scene.current_phase,
                    "acted_units": list(current_scene.acted_units),
                    "grid_size": current_scene.grid_size,
                    "battle_message": current_scene.battle_message
                }
            
            # Mission scene data
            if hasattr(current_scene, 'selected_mission'):
                save_data["mission_data"] = {
                    "selected_mission": current_scene.selected_mission,
                    "mission_progress": getattr(current_scene, 'mission_progress', {})
                }
        
        # Save settings
        save_data["settings"] = self._collect_settings_data(game_manager)
        
        return save_data
    
    def _serialize_units(self, units: List[Dict]) -> List[Dict]:
        """Serialize unit data for saving"""
        serialized = []
        for unit in units:
            # Create a copy and ensure all data is serializable
            unit_data = {}
            for key, value in unit.items():
                if isinstance(value, (str, int, float, bool, list, dict, type(None))):
                    unit_data[key] = value
                elif isinstance(value, tuple):
                    unit_data[key] = list(value)  # Convert tuples to lists
                else:
                    # Skip non-serializable data
                    continue
            serialized.append(unit_data)
        return serialized
    
    def _collect_settings_data(self, game_manager) -> Dict:
        """Collect game settings for saving"""
        settings = {
            "master_volume": 1.0,
            "music_volume": 0.7,
            "sfx_volume": 0.8,
            "fullscreen": False,
            "difficulty": "normal"
        }
        
        # Try to get actual settings from game manager
        if hasattr(game_manager, 'audio_system'):
            audio = game_manager.audio_system
            settings["master_volume"] = audio.master_volume
            settings["music_volume"] = audio.music_volume
            settings["sfx_volume"] = audio.sfx_volume
        
        return settings
    
    def _write_save_file(self, save_data: Dict, file_path: str):
        """Write save data to file with compression"""
        # Convert to JSON string
        json_data = json.dumps(save_data, indent=2)
        
        # Compress the data
        compressed_data = gzip.compress(json_data.encode('utf-8'))
        
        # Add checksum for integrity
        checksum = hashlib.md5(compressed_data).hexdigest()
        
        # Write to file
        with open(file_path, 'wb') as f:
            # Write checksum first
            f.write(checksum.encode('utf-8'))
            f.write(b'\n')
            # Write compressed data
            f.write(compressed_data)
    
    def _read_save_file(self, file_path: str) -> Optional[Dict]:
        """Read and decompress save file"""
        try:
            with open(file_path, 'rb') as f:
                # Read checksum
                checksum_line = f.readline()
                expected_checksum = checksum_line.decode('utf-8').strip()
                
                # Read compressed data
                compressed_data = f.read()
                
                # Verify checksum
                actual_checksum = hashlib.md5(compressed_data).hexdigest()
                if actual_checksum != expected_checksum:
                    print("Save file corrupted: checksum mismatch")
                    return None
                
                # Decompress and parse
                json_data = gzip.decompress(compressed_data).decode('utf-8')
                return json.loads(json_data)
                
        except Exception as e:
            print(f"Error reading save file: {e}")
            return None
    
    def _validate_save_data(self, save_data: Dict) -> bool:
        """Validate save data integrity"""
        required_keys = ["metadata", "game_state", "player_data"]
        
        for key in required_keys:
            if key not in save_data:
                print(f"Missing required save data key: {key}")
                return False
        
        # Check version compatibility
        save_version = save_data["metadata"].get("version", "unknown")
        if save_version != self.save_version:
            print(f"Save version mismatch: {save_version} vs {self.save_version}")
            # Could implement version migration here
            return False
        
        return True
    
    def _apply_save_data(self, save_data: Dict, game_manager):
        """Apply loaded save data to game manager"""
        # Restore basic game state
        game_manager.player_data = save_data["player_data"]
        game_manager.last_battle_result = save_data.get("last_battle_result")
        
        # Restore battle data if present
        if "battle_data" in save_data:
            battle_data = save_data["battle_data"]
            # This would need to restore the battle scene state
            # For now, just store it for later use
            game_manager._saved_battle_data = battle_data
        
        # Restore mission data if present
        if "mission_data" in save_data:
            mission_data = save_data["mission_data"]
            game_manager._saved_mission_data = mission_data
        
        # Apply settings
        if "settings" in save_data:
            self._apply_settings(save_data["settings"], game_manager)
        
        # Set game state (this should be last)
        from game.core.game_state import GameState
        try:
            target_state = GameState(save_data["game_state"])
            game_manager.change_state(target_state)
        except ValueError:
            print(f"Invalid game state in save: {save_data['game_state']}")
            # Default to main menu
            game_manager.change_state(GameState.MAIN_MENU)
    
    def _apply_settings(self, settings: Dict, game_manager):
        """Apply loaded settings to game manager"""
        if hasattr(game_manager, 'audio_system'):
            audio = game_manager.audio_system
            audio.set_master_volume(settings.get("master_volume", 1.0))
            audio.set_music_volume(settings.get("music_volume", 0.7))
            audio.set_sfx_volume(settings.get("sfx_volume", 0.8))
        
        # Apply other settings as needed
    
    def _find_save_file(self, save_name: str) -> Optional[str]:
        """Find a save file by name"""
        # Check different save directories
        search_paths = [
            os.path.join(self.save_dir, f"{save_name}.sav"),
            os.path.join(self.auto_save_dir, f"{save_name}.sav"),
            os.path.join(self.quick_save_dir, f"{save_name}.sav")
        ]
        
        for path in search_paths:
            if os.path.exists(path):
                return path
        
        return None
    
    def _cleanup_old_saves(self, directory: str, max_saves: int):
        """Clean up old save files, keeping only the newest ones"""
        try:
            save_files = []
            for filename in os.listdir(directory):
                if filename.endswith('.sav'):
                    filepath = os.path.join(directory, filename)
                    mtime = os.path.getmtime(filepath)
                    save_files.append((mtime, filepath))
            
            # Sort by modification time (newest first)
            save_files.sort(reverse=True)
            
            # Remove excess saves
            for _, filepath in save_files[max_saves:]:
                os.remove(filepath)
                print(f"Removed old save: {filepath}")
                
        except Exception as e:
            print(f"Error cleaning up saves: {e}")
    
    def get_save_list(self) -> List[Dict]:
        """Get list of available saves with metadata"""
        saves = []
        
        # Check all save directories
        directories = [
            (self.save_dir, "manual"),
            (self.auto_save_dir, "auto"),
            (self.quick_save_dir, "quick")
        ]
        
        for directory, save_type in directories:
            if not os.path.exists(directory):
                continue
                
            for filename in os.listdir(directory):
                if filename.endswith('.sav'):
                    filepath = os.path.join(directory, filename)
                    save_info = self._get_save_info(filepath, save_type)
                    if save_info:
                        saves.append(save_info)
        
        # Sort by timestamp (newest first)
        saves.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
        return saves
    
    def _get_save_info(self, filepath: str, save_type: str) -> Optional[Dict]:
        """Get save file information without fully loading it"""
        try:
            save_data = self._read_save_file(filepath)
            if not save_data or "metadata" not in save_data:
                return None
            
            metadata = save_data["metadata"]
            
            # Calculate file size
            file_size = os.path.getsize(filepath)
            
            return {
                "filename": os.path.basename(filepath),
                "filepath": filepath,
                "save_name": metadata.get("save_name", "Unknown"),
                "save_type": save_type,
                "timestamp": metadata.get("timestamp", ""),
                "version": metadata.get("version", "unknown"),
                "playtime": metadata.get("playtime", 0),
                "file_size": file_size,
                "player_level": save_data.get("player_data", {}).get("level", 1),
                "missions_completed": len(save_data.get("player_data", {}).get("missions_completed", []))
            }
            
        except Exception as e:
            print(f"Error reading save info from {filepath}: {e}")
            return None
    
    def delete_save(self, save_name: str) -> bool:
        """Delete a save file"""
        try:
            filepath = self._find_save_file(save_name)
            if filepath and os.path.exists(filepath):
                os.remove(filepath)
                print(f"Deleted save: {filepath}")
                return True
            else:
                print(f"Save file not found: {save_name}")
                return False
                
        except Exception as e:
            print(f"Error deleting save: {e}")
            return False
    
    def auto_save(self, game_manager) -> bool:
        """Create an automatic save"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        save_name = f"autosave_{timestamp}"
        return self.save_game(game_manager, save_name, "auto")
    
    def quick_save(self, game_manager, slot: int = 1) -> bool:
        """Create a quick save in the specified slot"""
        save_name = f"quicksave_slot_{slot}"
        return self.save_game(game_manager, save_name, "quick")
    
    def quick_load(self, game_manager, slot: int = 1) -> bool:
        """Load a quick save from the specified slot"""
        save_name = f"quicksave_slot_{slot}"
        return self.load_game(save_name, game_manager)
    
    def export_save(self, save_name: str, export_path: str) -> bool:
        """Export a save file to external location"""
        try:
            source_path = self._find_save_file(save_name)
            if not source_path:
                return False
            
            # Copy file to export location
            import shutil
            shutil.copy2(source_path, export_path)
            print(f"Save exported to: {export_path}")
            return True
            
        except Exception as e:
            print(f"Error exporting save: {e}")
            return False
    
    def import_save(self, import_path: str, save_name: str) -> bool:
        """Import a save file from external location"""
        try:
            if not os.path.exists(import_path):
                return False
            
            # Validate the import file
            save_data = self._read_save_file(import_path)
            if not save_data or not self._validate_save_data(save_data):
                print("Invalid save file for import")
                return False
            
            # Copy to saves directory
            target_path = os.path.join(self.save_dir, f"{save_name}.sav")
            import shutil
            shutil.copy2(import_path, target_path)
            
            print(f"Save imported as: {save_name}")
            return True
            
        except Exception as e:
            print(f"Error importing save: {e}")
            return False
