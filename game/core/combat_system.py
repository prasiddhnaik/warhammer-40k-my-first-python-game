"""
Combat System Module
Handles all combat calculations and mechanics
"""
import random
from typing import Dict, List, Tuple, Optional

class CombatSystem:
    """Manages combat mechanics, damage calculation, and special effects"""
    
    def __init__(self):
        self.damage_types = {
            "normal": {"armor_penetration": 1.0, "critical_chance": 0.1},
            "armor_piercing": {"armor_penetration": 1.5, "critical_chance": 0.15},
            "explosive": {"armor_penetration": 0.8, "critical_chance": 0.2, "area_damage": True},
            "psychic": {"armor_penetration": 2.0, "critical_chance": 0.05, "ignores_armor": True}
        }
    
    def calculate_damage(self, attacker: Dict, target: Dict, damage_type: str = "normal") -> Dict:
        """Calculate damage dealt from attacker to target"""
        base_damage = attacker.get("attack", 10)
        target_defense = target.get("defense", 0)
        
        # Get damage type properties
        damage_props = self.damage_types.get(damage_type, self.damage_types["normal"])
        
        # Calculate armor effectiveness
        if damage_props.get("ignores_armor", False):
            effective_defense = 0
        else:
            effective_defense = target_defense * damage_props["armor_penetration"]
        
        # Base damage calculation with randomness
        damage = max(1, base_damage - effective_defense // 2)
        damage += random.randint(-3, 3)
        
        # Check for critical hit
        is_critical = random.random() < damage_props["critical_chance"]
        if is_critical:
            damage = int(damage * 1.5)
        
        # Apply special effects based on abilities
        damage_modifiers = self._apply_ability_modifiers(attacker, target, damage)
        final_damage = max(1, damage + damage_modifiers.get("bonus_damage", 0))
        
        return {
            "damage": final_damage,
            "is_critical": is_critical,
            "damage_type": damage_type,
            "special_effects": damage_modifiers.get("effects", [])
        }
    
    def _apply_ability_modifiers(self, attacker: Dict, target: Dict, base_damage: int) -> Dict:
        """Apply damage modifiers based on unit abilities"""
        modifiers = {"bonus_damage": 0, "effects": []}
        
        attacker_abilities = attacker.get("abilities", [])
        
        # Space Marine abilities
        if "bolter_fire" in attacker_abilities:
            modifiers["bonus_damage"] += 2
            modifiers["effects"].append("Bolter rounds pierce armor")
        
        if "power_fist" in attacker_abilities:
            modifiers["bonus_damage"] += 5
            modifiers["effects"].append("Power weapon disrupts energy fields")
        
        # Ork abilities
        if "waaagh" in attacker_abilities:
            if random.random() < 0.3:  # 30% chance
                modifiers["bonus_damage"] += 3
                modifiers["effects"].append("WAAAGH! fury increases damage")
        
        # Tau abilities
        if "pulse_rifle" in attacker_abilities:
            modifiers["bonus_damage"] += 1
            modifiers["effects"].append("Pulse technology is highly effective")
        
        return modifiers
    
    def apply_damage(self, target: Dict, damage_result: Dict) -> Dict:
        """Apply calculated damage to target and return result"""
        damage = damage_result["damage"]
        old_hp = target["hp"]
        target["hp"] = max(0, target["hp"] - damage)
        
        result = {
            "target": target,
            "damage_dealt": damage,
            "hp_before": old_hp,
            "hp_after": target["hp"],
            "is_defeated": target["hp"] <= 0,
            "is_critical": damage_result["is_critical"],
            "special_effects": damage_result["special_effects"]
        }
        
        return result
    
    def get_attack_range_positions(self, start_pos: Tuple[int, int], attack_range: int, 
                                 grid_size: Tuple[int, int]) -> List[Tuple[int, int]]:
        """Calculate all positions within attack range"""
        positions = []
        x, y = start_pos
        
        for dx in range(-attack_range, attack_range + 1):
            for dy in range(-attack_range, attack_range + 1):
                if abs(dx) + abs(dy) <= attack_range:  # Manhattan distance
                    new_x, new_y = x + dx, y + dy
                    
                    # Check bounds
                    if 0 <= new_x < grid_size[0] and 0 <= new_y < grid_size[1]:
                        # Skip the unit's own position
                        if new_x != x or new_y != y:
                            positions.append((new_x, new_y))
        
        return positions
    
    def get_movement_range_positions(self, start_pos: Tuple[int, int], move_range: int,
                                   grid_size: Tuple[int, int], occupied_cells: set) -> List[Tuple[int, int]]:
        """Calculate available movement positions using pathfinding"""
        positions = []
        to_check = [start_pos]
        checked = set([start_pos])
        
        for step in range(move_range):
            new_to_check = []
            
            for pos in to_check:
                x, y = pos
                
                # Check all four directions
                for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                    new_x, new_y = x + dx, y + dy
                    
                    # Skip if out of bounds
                    if not (0 <= new_x < grid_size[0] and 0 <= new_y < grid_size[1]):
                        continue
                    
                    # Skip if already checked
                    if (new_x, new_y) in checked:
                        continue
                    
                    # Skip if occupied
                    if (new_x, new_y) in occupied_cells:
                        continue
                    
                    # Add to results
                    positions.append((new_x, new_y))
                    new_to_check.append((new_x, new_y))
                    checked.add((new_x, new_y))
            
            to_check = new_to_check
        
        return positions
    
    def calculate_unit_threat_level(self, unit: Dict) -> float:
        """Calculate a unit's threat level for AI decision making"""
        hp_factor = unit.get("hp", 1) / unit.get("max_hp", 1)
        attack_power = unit.get("attack", 0)
        defense_power = unit.get("defense", 0)
        mobility = unit.get("move_range", 1) + unit.get("attack_range", 1)
        
        # Special abilities increase threat
        ability_bonus = len(unit.get("abilities", [])) * 0.1
        
        threat = (attack_power * 0.4 + defense_power * 0.2 + mobility * 0.2) * hp_factor + ability_bonus
        return threat
