"""
Audio System Module
Handles sound effects, music, and audio management
"""
import pygame
import os
import random
import numpy as np
from typing import Dict, List, Optional

class AudioSystem:
    """Manages all audio for the game including music and sound effects"""
    
    def __init__(self):
        # Initialize pygame mixer if not already done
        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
        
        self.master_volume = 0.7
        self.music_volume = 0.5
        self.sfx_volume = 0.8
        
        # Audio caches
        self.sound_cache: Dict[str, pygame.mixer.Sound] = {}
        self.music_tracks: Dict[str, str] = {}
        
        # Current state
        self.current_music = None
        self.music_playing = False
        
        # Sound effect categories
        self.sfx_categories = {
            "combat": ["bolter_fire", "explosion", "sword_clash", "plasma_shot"],
            "ui": ["button_click", "button_hover", "menu_transition"],
            "ambient": ["battlefield_ambience", "wind", "machinery"],
            "voice": ["space_marine_battle_cry", "ork_waaagh", "tau_for_greater_good"]
        }
        
        # Initialize audio paths
        self.audio_dir = os.path.join("game", "assets", "sounds")
        self._create_audio_directories()
        self._generate_placeholder_sounds()
    
    def _create_audio_directories(self):
        """Create audio directory structure if it doesn't exist"""
        directories = [
            self.audio_dir,
            os.path.join(self.audio_dir, "music"),
            os.path.join(self.audio_dir, "sfx", "combat"),
            os.path.join(self.audio_dir, "sfx", "ui"),
            os.path.join(self.audio_dir, "sfx", "ambient"),
            os.path.join(self.audio_dir, "sfx", "voice")
        ]
        
        for dir_path in directories:
            os.makedirs(dir_path, exist_ok=True)
    
    def _generate_placeholder_sounds(self):
        """Generate basic placeholder sounds using pygame"""
        # Create basic sound effects programmatically with better quality
        self._create_procedural_sound("button_click", frequency=800, duration=0.1, wave_type="sine")
        self._create_procedural_sound("button_hover", frequency=600, duration=0.05, wave_type="sine")

        # Combat sounds
        self._create_procedural_sound("bolter_fire", frequency=300, duration=0.3, wave_type="burst", burst_count=5)
        self._create_procedural_sound("explosion", frequency=100, duration=0.8, wave_type="explosion")
        self._create_procedural_sound("sword_clash", frequency=800, duration=0.25, wave_type="metallic")
        self._create_procedural_sound("plasma_shot", frequency=200, duration=0.4, wave_type="plasma")
        self._create_procedural_sound("pulse_rifle", frequency=150, duration=0.2, wave_type="pulse")
        self._create_procedural_sound("waaagh_battle_cry", frequency=120, duration=1.0, wave_type="ork_cry")
        self._create_procedural_sound("generic_attack", frequency=250, duration=0.2, wave_type="impact")

        # Combat impact sounds
        self._create_procedural_sound("critical_hit", frequency=600, duration=0.4, wave_type="critical")
        self._create_procedural_sound("impact", frequency=80, duration=0.15, wave_type="thud")
        self._create_procedural_sound("unit_death", frequency=50, duration=0.6, wave_type="death_rattle")

        # Walking/movement sounds
        self._create_procedural_sound("footstep_light", frequency=200, duration=0.1, wave_type="thud")
        self._create_procedural_sound("footstep_heavy", frequency=100, duration=0.15, wave_type="thud")
        self._create_procedural_sound("armor_clank", frequency=400, duration=0.08, wave_type="metallic")
        self._create_procedural_sound("movement_start", frequency=300, duration=0.2, wave_type="burst")
    
    def _create_procedural_sound(self, name: str, frequency: int, duration: float,
                               wave_type: str = "sine", fade_out: float = 0.7, burst_count: int = 1):
        """Create a basic procedural sound effect"""
        sample_rate = 22050
        frames = int(duration * sample_rate)

        # Generate waveform based on type
        samples = []
        for i in range(frames):
            t = i / sample_rate
            progress = t / duration

            import math
            if wave_type == "burst":
                # Repeating bursts (e.g., bolter fire) - create short pulses
                if burst_count < 1:
                    burst_count = 1
                position = progress * burst_count
                frac = position - int(position)
                # active during first 40% of each burst
                if frac < 0.4:
                    env = (1 - progress ** fade_out)
                    sample = 7000 * math.sin(2 * math.pi * frequency * t) * env
                else:
                    sample = 0
            elif wave_type == "explosion":
                # Controlled noisy explosion with decay
                sample = int(random.randint(-14000, 14000) * (1 - progress) ** 2)
            elif wave_type == "metallic":
                # Metallic / clang using harmonics
                sample = 0
                for h in [1, 2, 3, 5]:
                    sample += int(3000 * (1/h) * (1 if int(frequency * h * t * 2) % 2 else -1))
                sample = int(sample * (1 - progress))
            elif wave_type == "plasma":
                # Plasma: sawtooth with subtle noise
                sample = int(3000 * (2 * (frequency * t % 1) - 1) * (1 - progress ** fade_out)) + int(random.randint(-800, 800) * (1 - progress))
            elif wave_type == "pulse":
                # Short square pulse
                sample = 6000 * (1 if math.sin(2 * math.pi * frequency * t) > 0 else -1) * (1 - progress ** fade_out)
            elif wave_type == "ork_cry":
                # Low noisy chant for orks
                sample = int(random.randint(-8000, 8000) * (0.5 + 0.5 * math.sin(2 * math.pi * 3 * t)) * (1 - progress))
            elif wave_type == "critical":
                # High pitched short burst
                sample = int(10000 * math.sin(2 * math.pi * (frequency * 2) * t) * (1 - progress ** (fade_out/2)))
            elif wave_type == "thud":
                # Low thud
                sample = int(8000 * math.sin(2 * math.pi * (frequency/2) * t) * (1 - progress) )
            elif wave_type == "death_rattle":
                # Low, rattling noise
                sample = int(random.randint(-6000, 6000) * (1 - progress) * math.sin(2 * math.pi * 30 * t))
            elif wave_type == "noise":
                # Controlled noise for generic effects
                sample = int(random.randint(-12000, 12000) * (1 - progress))
            elif wave_type == "sine":
                # Clean sine wave for UI sounds
                sample = int(8000 * math.sin(2 * math.pi * frequency * t) * (1 - progress ** fade_out))
            elif wave_type == "square":
                # Square wave for mechanical sounds
                sample = int(6000 * (1 if math.sin(2 * math.pi * frequency * t) > 0 else -1) * (1 - progress ** fade_out))
            elif wave_type == "sawtooth":
                # Sawtooth wave for weapon sounds
                sample = int(4000 * (2 * (frequency * t % 1) - 1) * (1 - progress ** fade_out))
            else:
                # Default sine wave
                sample = int(6000 * math.sin(2 * math.pi * frequency * t) * (1 - progress ** fade_out))

            samples.append(int(sample))

        # Convert to NumPy int16 array and ensure proper channels for mixer
        try:
            arr = np.asarray(samples, dtype=np.int16)
            # Clip just in case
            arr = np.clip(arr, -32768, 32767).astype(np.int16)
            mixer_info = pygame.mixer.get_init()
            channels = 2
            if mixer_info and len(mixer_info) >= 3:
                channels = mixer_info[2]
            if channels == 2:
                stereo = np.column_stack((arr, arr))
                sound = pygame.sndarray.make_sound(stereo)
            else:
                sound = pygame.sndarray.make_sound(arr)
            self.sound_cache[name] = sound
        except Exception as e:
            # Fail gracefully if procedural generation fails
            print(f"Audio generation failed for '{name}': {e}")
    
    def play_sound(self, sound_name: str, volume: Optional[float] = None) -> bool:
        """Play a sound effect"""
        try:
            if sound_name in self.sound_cache:
                sound = self.sound_cache[sound_name]
                if volume is None:
                    volume = self.sfx_volume
                sound.set_volume(volume * self.master_volume)
                sound.play()
                return True
            else:
                # Try to load from file
                return self._load_and_play_sound(sound_name, volume)
        except Exception as e:
            print(f"Error playing sound '{sound_name}': {e}")
            return False
    
    def _load_and_play_sound(self, sound_name: str, volume: Optional[float] = None) -> bool:
        """Load a sound from file and play it"""
        # Look for sound file in various formats
        for category in self.sfx_categories.values():
            if sound_name in category:
                category_name = [k for k, v in self.sfx_categories.items() if sound_name in v][0]
                break
        else:
            category_name = "ui"  # Default category
        
        sound_path = os.path.join(self.audio_dir, "sfx", category_name, f"{sound_name}.wav")
        
        # Try alternative formats if wav doesn't exist
        if not os.path.exists(sound_path):
            for ext in [".ogg", ".mp3"]:
                alt_path = os.path.join(self.audio_dir, "sfx", category_name, f"{sound_name}{ext}")
                if os.path.exists(alt_path):
                    sound_path = alt_path
                    break
        
        try:
            if os.path.exists(sound_path):
                sound = pygame.mixer.Sound(sound_path)
                self.sound_cache[sound_name] = sound
                
                if volume is None:
                    volume = self.sfx_volume
                sound.set_volume(volume * self.master_volume)
                sound.play()
                return True
        except Exception as e:
            print(f"Could not load sound file '{sound_path}': {e}")
        
        return False
    
    def play_music(self, track_name: str, loop: bool = True, fade_in: float = 0.0) -> bool:
        """Play background music"""
        music_path = os.path.join(self.audio_dir, "music", f"{track_name}.ogg")
        
        # Try alternative formats
        if not os.path.exists(music_path):
            for ext in [".mp3", ".wav"]:
                alt_path = os.path.join(self.audio_dir, "music", f"{track_name}{ext}")
                if os.path.exists(alt_path):
                    music_path = alt_path
                    break
        
        try:
            if os.path.exists(music_path):
                pygame.mixer.music.load(music_path)
                pygame.mixer.music.set_volume(self.music_volume * self.master_volume)
                
                loops = -1 if loop else 0
                if fade_in > 0:
                    pygame.mixer.music.play(loops, fade_ms=int(fade_in * 1000))
                else:
                    pygame.mixer.music.play(loops)
                
                self.current_music = track_name
                self.music_playing = True
                return True
            else:
                print(f"Music file not found: {music_path}")
                return False
        except Exception as e:
            print(f"Error playing music '{track_name}': {e}")
            return False
    
    def stop_music(self, fade_out: float = 0.0):
        """Stop currently playing music"""
        if fade_out > 0:
            pygame.mixer.music.fadeout(int(fade_out * 1000))
        else:
            pygame.mixer.music.stop()
        
        self.music_playing = False
        self.current_music = None
    
    def set_master_volume(self, volume: float):
        """Set master volume (0.0 to 1.0)"""
        self.master_volume = max(0.0, min(1.0, volume))
        if self.music_playing:
            pygame.mixer.music.set_volume(self.music_volume * self.master_volume)
    
    def set_music_volume(self, volume: float):
        """Set music volume (0.0 to 1.0)"""
        self.music_volume = max(0.0, min(1.0, volume))
        if self.music_playing:
            pygame.mixer.music.set_volume(self.music_volume * self.master_volume)
    
    def set_sfx_volume(self, volume: float):
        """Set sound effects volume (0.0 to 1.0)"""
        self.sfx_volume = max(0.0, min(1.0, volume))
    
    def play_combat_sequence(self, attacker_faction: str, target_faction: str, 
                           damage_result: Dict):
        """Play a sequence of sounds for combat"""
        # Attacker sound
        if attacker_faction == "space_marines":
            self.play_sound("bolter_fire")
        elif attacker_faction == "orks":
            self.play_sound("waaagh_battle_cry")
        elif attacker_faction == "tau":
            self.play_sound("pulse_rifle")
        else:
            self.play_sound("generic_attack")
        
        # Impact sound with delay
        pygame.time.wait(200)  # Small delay for impact
        
        if damage_result.get("is_critical", False):
            self.play_sound("critical_hit")
        else:
            self.play_sound("impact")
        
        # Death sound if unit defeated
        if damage_result.get("target", {}).get("hp", 1) <= 0:
            pygame.time.wait(300)
            self.play_sound("unit_death")
    
    def play_ui_sound(self, action: str):
        """Play UI-related sounds"""
        ui_sounds = {
            "button_click": "button_click",
            "button_hover": "button_hover",
            "menu_open": "menu_transition",
            "turn_start": "turn_bell",
            "victory": "victory_fanfare",
            "defeat": "defeat_sound"
        }

        if action in ui_sounds:
            self.play_sound(ui_sounds[action])

    def play_movement_sound(self, unit_type: str = "generic", sound_type: str = "footstep"):
        """Play movement-related sounds"""
        movement_sounds = {
            "footstep": "footstep_light",
            "heavy_footstep": "footstep_heavy",
            "armor_clank": "armor_clank",
            "movement_start": "movement_start"
        }

        sound_name = movement_sounds.get(sound_type, "footstep_light")

        # Adjust volume based on unit type
        volume = 0.3  # Base volume
        if unit_type in ["devastator", "terminator", "dreadnought"]:
            volume = 0.5  # Heavier units make more noise
            if sound_type == "footstep":
                sound_name = "footstep_heavy"
        elif unit_type in ["scout", "tau"]:
            volume = 0.2  # Lighter units are quieter

        self.play_sound(sound_name, volume)
    
    def get_recommended_battle_music(self, player_faction: str, enemy_faction: str) -> str:
        """Get recommended battle music based on factions"""
        faction_themes = {
            "space_marines": "imperial_march",
            "chaos_marines": "chaos_theme", 
            "orks": "waaagh_theme",
            "tau": "greater_good_theme",
            "eldar": "ancient_melodies",
            "necrons": "tomb_awakening"
        }
        
        # Prefer player faction theme, fall back to generic
        return faction_themes.get(player_faction, "generic_battle_theme")
    
    def cleanup(self):
        """Clean up audio resources"""
        pygame.mixer.music.stop()
        pygame.mixer.stop()
        self.sound_cache.clear()
        self.music_playing = False
