"""
Visual Effects System
Particle effects, animations, and visual feedback for enhanced gameplay
"""
import pygame
import random
import math
from typing import List, Tuple, Dict, Optional
from enum import Enum

class EffectType(Enum):
    EXPLOSION = "explosion"
    MUZZLE_FLASH = "muzzle_flash"
    IMPACT = "impact"
    HEAL = "heal"
    BUFF = "buff"
    DEBUFF = "debuff"
    DEATH = "death"
    MOVEMENT_TRAIL = "movement_trail"
    CHARGE = "charge"

class Particle:
    """Individual particle for effects"""
    
    def __init__(self, x: float, y: float, vx: float, vy: float, 
                 color: Tuple[int, int, int], life: float, size: float = 2):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.max_life = life
        self.life = life
        self.size = size
        self.gravity = 0.1
        self.fade = True
        
    def update(self, dt: float):
        """Update particle physics"""
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += self.gravity * dt
        self.life -= dt
        
        # Fade effect
        if self.fade:
            fade_factor = self.life / self.max_life
            self.color = tuple(int(c * fade_factor) for c in self.color)
    
    def draw(self, surface: pygame.Surface):
        """Draw the particle"""
        if self.life > 0:
            pos = (int(self.x), int(self.y))
            if 0 <= pos[0] < surface.get_width() and 0 <= pos[1] < surface.get_height():
                pygame.draw.circle(surface, self.color, pos, max(1, int(self.size)))
    
    def is_alive(self) -> bool:
        """Check if particle is still alive"""
        return self.life > 0

class Effect:
    """Base class for visual effects"""
    
    def __init__(self, x: float, y: float, duration: float):
        self.x = x
        self.y = y
        self.duration = duration
        self.elapsed = 0.0
        self.particles: List[Particle] = []
        self.active = True
    
    def update(self, dt: float):
        """Update effect"""
        self.elapsed += dt
        
        # Update particles
        for particle in self.particles[:]:
            particle.update(dt)
            if not particle.is_alive():
                self.particles.remove(particle)
        
        # Check if effect is finished
        if self.elapsed >= self.duration and len(self.particles) == 0:
            self.active = False
    
    def draw(self, surface: pygame.Surface):
        """Draw effect"""
        for particle in self.particles:
            particle.draw(surface)
    
    def is_active(self) -> bool:
        """Check if effect is still active"""
        return self.active

class ExplosionEffect(Effect):
    """Explosion particle effect"""
    
    def __init__(self, x: float, y: float, intensity: float = 1.0):
        super().__init__(x, y, 2.0)
        self.intensity = intensity
        self._create_explosion_particles()
    
    def _create_explosion_particles(self):
        """Create explosion particles"""
        particle_count = int(20 * self.intensity)
        
        for _ in range(particle_count):
            # Random direction
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(50, 150) * self.intensity
            
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            
            # Fire colors
            colors = [
                (255, 100, 0),   # Orange
                (255, 200, 0),   # Yellow
                (255, 0, 0),     # Red
                (200, 50, 0)     # Dark red
            ]
            color = random.choice(colors)
            
            life = random.uniform(0.5, 1.5)
            size = random.uniform(2, 6) * self.intensity
            
            particle = Particle(self.x, self.y, vx, vy, color, life, size)
            particle.gravity = random.uniform(20, 50)
            self.particles.append(particle)

class MuzzleFlashEffect(Effect):
    """Muzzle flash effect for weapon firing"""
    
    def __init__(self, x: float, y: float, direction: Tuple[float, float]):
        super().__init__(x, y, 0.2)
        self.direction = direction
        self._create_muzzle_flash()
    
    def _create_muzzle_flash(self):
        """Create muzzle flash particles"""
        # Direction vector
        dx, dy = self.direction
        
        for _ in range(8):
            # Spread around the direction
            angle_offset = random.uniform(-0.5, 0.5)
            base_angle = math.atan2(dy, dx)
            angle = base_angle + angle_offset
            
            speed = random.uniform(100, 200)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            
            # Bright flash colors
            colors = [(255, 255, 200), (255, 255, 100), (255, 200, 100)]
            color = random.choice(colors)
            
            life = random.uniform(0.1, 0.3)
            size = random.uniform(1, 3)
            
            particle = Particle(self.x, self.y, vx, vy, color, life, size)
            particle.gravity = 0  # No gravity for muzzle flash
            self.particles.append(particle)

class ImpactEffect(Effect):
    """Impact effect when projectiles hit targets"""
    
    def __init__(self, x: float, y: float, impact_type: str = "normal"):
        super().__init__(x, y, 1.0)
        self.impact_type = impact_type
        self._create_impact_particles()
    
    def _create_impact_particles(self):
        """Create impact particles"""
        if self.impact_type == "critical":
            particle_count = 15
            colors = [(255, 255, 0), (255, 200, 0), (255, 100, 0)]
        else:
            particle_count = 8
            colors = [(150, 150, 150), (100, 100, 100), (200, 200, 200)]
        
        for _ in range(particle_count):
            # Scatter in all directions
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(30, 80)
            
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed - 20  # Slight upward bias
            
            color = random.choice(colors)
            life = random.uniform(0.3, 0.8)
            size = random.uniform(1, 3)
            
            particle = Particle(self.x, self.y, vx, vy, color, life, size)
            self.particles.append(particle)

class HealEffect(Effect):
    """Healing visual effect"""
    
    def __init__(self, x: float, y: float):
        super().__init__(x, y, 1.5)
        self._create_heal_particles()
    
    def _create_heal_particles(self):
        """Create healing particles that float upward"""
        for _ in range(12):
            # Gentle upward movement with some spread
            vx = random.uniform(-20, 20)
            vy = random.uniform(-80, -40)
            
            # Green healing colors
            colors = [(0, 255, 0), (100, 255, 100), (0, 200, 100)]
            color = random.choice(colors)
            
            life = random.uniform(1.0, 1.8)
            size = random.uniform(2, 4)
            
            particle = Particle(self.x, self.y, vx, vy, color, life, size)
            particle.gravity = -10  # Float upward
            self.particles.append(particle)

class BuffEffect(Effect):
    """Buff/enhancement visual effect"""
    
    def __init__(self, x: float, y: float, buff_type: str = "generic"):
        super().__init__(x, y, 2.0)
        self.buff_type = buff_type
        self._create_buff_particles()
    
    def _create_buff_particles(self):
        """Create buff particles"""
        if self.buff_type == "attack":
            colors = [(255, 100, 100), (255, 150, 150)]
        elif self.buff_type == "defense":
            colors = [(100, 100, 255), (150, 150, 255)]
        else:
            colors = [(255, 255, 100), (200, 200, 100)]
        
        for _ in range(8):
            # Circular motion around the unit
            angle = random.uniform(0, 2 * math.pi)
            radius = 20
            
            vx = math.cos(angle) * 30
            vy = math.sin(angle) * 30
            
            color = random.choice(colors)
            life = random.uniform(1.5, 2.5)
            size = random.uniform(2, 4)
            
            # Start particles in a circle around the unit
            start_x = self.x + math.cos(angle) * radius
            start_y = self.y + math.sin(angle) * radius
            
            particle = Particle(start_x, start_y, vx, vy, color, life, size)
            particle.gravity = 0
            self.particles.append(particle)

class DeathEffect(Effect):
    """Death animation effect"""
    
    def __init__(self, x: float, y: float, unit_type: str = "normal"):
        super().__init__(x, y, 2.5)
        self.unit_type = unit_type
        self._create_death_particles()
    
    def _create_death_particles(self):
        """Create death particles"""
        particle_count = 20 if self.unit_type == "important" else 12
        
        for _ in range(particle_count):
            # Explosive outward motion
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(40, 120)
            
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed - 30
            
            # Dark colors for death
            colors = [(100, 0, 0), (150, 50, 50), (80, 80, 80), (120, 120, 120)]
            color = random.choice(colors)
            
            life = random.uniform(1.0, 2.0)
            size = random.uniform(2, 5)
            
            particle = Particle(self.x, self.y, vx, vy, color, life, size)
            self.particles.append(particle)

class MovementTrailEffect(Effect):
    """Trail effect for moving units"""
    
    def __init__(self, x: float, y: float, color: Tuple[int, int, int] = (100, 100, 255)):
        super().__init__(x, y, 0.5)
        self.color = color
        self._create_trail_particles()
    
    def _create_trail_particles(self):
        """Create trail particles"""
        for _ in range(3):
            # Small random movement
            vx = random.uniform(-10, 10)
            vy = random.uniform(-10, 10)
            
            life = random.uniform(0.3, 0.6)
            size = random.uniform(1, 2)
            
            particle = Particle(self.x, self.y, vx, vy, self.color, life, size)
            particle.gravity = 0
            self.particles.append(particle)

class VisualEffectsManager:
    """Manages all visual effects in the game"""
    
    def __init__(self):
        self.effects: List[Effect] = []
        self.screen_shake = 0.0
        self.shake_duration = 0.0
        
    def add_effect(self, effect_type: EffectType, x: float, y: float, **kwargs):
        """Add a visual effect"""
        if effect_type == EffectType.EXPLOSION:
            effect = ExplosionEffect(x, y, kwargs.get("intensity", 1.0))
            self._add_screen_shake(0.3, 5.0)
        elif effect_type == EffectType.MUZZLE_FLASH:
            direction = kwargs.get("direction", (1, 0))
            effect = MuzzleFlashEffect(x, y, direction)
        elif effect_type == EffectType.IMPACT:
            impact_type = kwargs.get("impact_type", "normal")
            effect = ImpactEffect(x, y, impact_type)
            if impact_type == "critical":
                self._add_screen_shake(0.2, 3.0)
        elif effect_type == EffectType.HEAL:
            effect = HealEffect(x, y)
        elif effect_type == EffectType.BUFF:
            buff_type = kwargs.get("buff_type", "generic")
            effect = BuffEffect(x, y, buff_type)
        elif effect_type == EffectType.DEATH:
            unit_type = kwargs.get("unit_type", "normal")
            effect = DeathEffect(x, y, unit_type)
            self._add_screen_shake(0.4, 4.0)
        elif effect_type == EffectType.MOVEMENT_TRAIL:
            color = kwargs.get("color", (100, 100, 255))
            effect = MovementTrailEffect(x, y, color)
        else:
            return  # Unknown effect type
        
        self.effects.append(effect)
    
    def _add_screen_shake(self, duration: float, intensity: float):
        """Add screen shake effect"""
        self.shake_duration = max(self.shake_duration, duration)
        self.screen_shake = max(self.screen_shake, intensity)
    
    def update(self, dt: float):
        """Update all effects"""
        # Update effects
        for effect in self.effects[:]:
            effect.update(dt)
            if not effect.is_active():
                self.effects.remove(effect)
        
        # Update screen shake
        if self.shake_duration > 0:
            self.shake_duration -= dt
            if self.shake_duration <= 0:
                self.screen_shake = 0.0
    
    def draw(self, surface: pygame.Surface):
        """Draw all effects"""
        for effect in self.effects:
            effect.draw(surface)
    
    def get_screen_offset(self) -> Tuple[int, int]:
        """Get screen offset for screen shake effect"""
        if self.screen_shake > 0:
            offset_x = random.randint(-int(self.screen_shake), int(self.screen_shake))
            offset_y = random.randint(-int(self.screen_shake), int(self.screen_shake))
            return (offset_x, offset_y)
        return (0, 0)
    
    def clear_effects(self):
        """Clear all effects"""
        self.effects.clear()
        self.screen_shake = 0.0
        self.shake_duration = 0.0
    
    def create_combat_effects(self, attacker_pos: Tuple[int, int], 
                            target_pos: Tuple[int, int], 
                            damage_result: Dict):
        """Create a sequence of effects for combat"""
        # Convert grid positions to screen positions (this would need actual conversion)
        attacker_screen = (attacker_pos[0] * 64 + 32, attacker_pos[1] * 64 + 32)
        target_screen = (target_pos[0] * 64 + 32, target_pos[1] * 64 + 32)
        
        # Muzzle flash at attacker position
        direction = (target_screen[0] - attacker_screen[0], target_screen[1] - attacker_screen[1])
        length = math.sqrt(direction[0]**2 + direction[1]**2)
        if length > 0:
            direction = (direction[0] / length, direction[1] / length)
        
        self.add_effect(EffectType.MUZZLE_FLASH, attacker_screen[0], attacker_screen[1], 
                       direction=direction)
        
        # Impact at target position
        impact_type = "critical" if damage_result.get("is_critical", False) else "normal"
        self.add_effect(EffectType.IMPACT, target_screen[0], target_screen[1], 
                       impact_type=impact_type)
        
        # Death effect if unit was defeated
        if damage_result.get("is_defeated", False):
            unit_type = "important" if damage_result.get("target", {}).get("max_hp", 0) > 150 else "normal"
            self.add_effect(EffectType.DEATH, target_screen[0], target_screen[1], 
                           unit_type=unit_type)
    
    def create_movement_trail(self, from_pos: Tuple[int, int], to_pos: Tuple[int, int], 
                            faction: str):
        """Create movement trail effects"""
        # Faction-specific trail colors
        faction_colors = {
            "space_marines": (100, 100, 255),
            "orks": (100, 255, 100),
            "tau": (255, 200, 100),
            "chaos_marines": (255, 100, 100),
            "eldar": (200, 100, 255),
            "necrons": (100, 255, 200)
        }
        
        color = faction_colors.get(faction, (150, 150, 150))
        
        # Create trail particles along the path
        steps = 5
        for i in range(steps):
            t = i / (steps - 1)
            x = from_pos[0] * (1 - t) + to_pos[0] * t
            y = from_pos[1] * (1 - t) + to_pos[1] * t
            
            screen_x = x * 64 + 32
            screen_y = y * 64 + 32
            
            self.add_effect(EffectType.MOVEMENT_TRAIL, screen_x, screen_y, color=color)
    
    def create_ability_effect(self, pos: Tuple[int, int], ability_name: str):
        """Create effects for special abilities"""
        screen_pos = (pos[0] * 64 + 32, pos[1] * 64 + 32)
        
        if "heal" in ability_name.lower():
            self.add_effect(EffectType.HEAL, screen_pos[0], screen_pos[1])
        elif "buff" in ability_name.lower() or "aura" in ability_name.lower():
            self.add_effect(EffectType.BUFF, screen_pos[0], screen_pos[1])
        elif "explosive" in ability_name.lower() or "grenade" in ability_name.lower():
            self.add_effect(EffectType.EXPLOSION, screen_pos[0], screen_pos[1], intensity=1.5)
        else:
            # Generic magical/energy effect
            self.add_effect(EffectType.BUFF, screen_pos[0], screen_pos[1], buff_type="energy")
