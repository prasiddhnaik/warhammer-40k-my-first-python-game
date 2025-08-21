"""
Abilities System Module
Advanced ability system for units with cooldowns, targeting, and effects
"""
from typing import Dict, List, Tuple, Optional, Callable
from enum import Enum
import random

class AbilityType(Enum):
    ACTIVE = "active"           # Requires manual activation
    PASSIVE = "passive"         # Always active
    TRIGGERED = "triggered"     # Activates under certain conditions
    AURA = "aura"              # Affects nearby units

class TargetType(Enum):
    SELF = "self"
    SINGLE_ENEMY = "single_enemy"
    SINGLE_ALLY = "single_ally"
    AREA_ENEMY = "area_enemy"
    AREA_ALLY = "area_ally"
    AREA_ALL = "area_all"
    NO_TARGET = "no_target"

class Ability:
    """Individual ability definition"""
    
    def __init__(self, name: str, description: str, ability_type: AbilityType,
                 target_type: TargetType, cooldown: int = 0, range_value: int = 1,
                 area_size: int = 1, effect_function: Optional[Callable] = None):
        self.name = name
        self.description = description
        self.ability_type = ability_type
        self.target_type = target_type
        self.cooldown = cooldown
        self.range = range_value
        self.area_size = area_size
        self.effect_function = effect_function
        
        # State tracking
        self.current_cooldown = 0
        self.uses_remaining = -1  # -1 = unlimited
        
    def can_use(self) -> bool:
        """Check if ability can be used"""
        return (self.current_cooldown <= 0 and 
                (self.uses_remaining == -1 or self.uses_remaining > 0))
    
    def use(self) -> bool:
        """Use the ability (decrements cooldown/uses)"""
        if not self.can_use():
            return False
        
        self.current_cooldown = self.cooldown
        if self.uses_remaining > 0:
            self.uses_remaining -= 1
        
        return True
    
    def tick_cooldown(self):
        """Reduce cooldown by 1 (call each turn)"""
        if self.current_cooldown > 0:
            self.current_cooldown -= 1

class AbilitySystem:
    """Manages all abilities and their effects"""
    
    def __init__(self):
        self.abilities_registry = {}
        self._initialize_abilities()
    
    def _initialize_abilities(self):
        """Initialize all game abilities"""
        
        # Space Marine Abilities
        self.register_ability(Ability(
            "bolter_fire", "Rapid fire attack with chance to hit multiple times",
            AbilityType.ACTIVE, TargetType.SINGLE_ENEMY, cooldown=2, range_value=3,
            effect_function=self._bolter_fire_effect
        ))
        
        self.register_ability(Ability(
            "frag_grenade", "Explosive attack that damages area",
            AbilityType.ACTIVE, TargetType.AREA_ENEMY, cooldown=4, range_value=4, area_size=2,
            effect_function=self._frag_grenade_effect
        ))
        
        self.register_ability(Ability(
            "power_fist", "Devastating melee attack that ignores armor",
            AbilityType.ACTIVE, TargetType.SINGLE_ENEMY, cooldown=3, range_value=1,
            effect_function=self._power_fist_effect
        ))
        
        self.register_ability(Ability(
            "command_aura", "Buffs nearby allies with leadership bonus",
            AbilityType.ACTIVE, TargetType.NO_TARGET, cooldown=5, range_value=0,
            effect_function=self._command_aura_effect
        ))
        
        self.register_ability(Ability(
            "storm_bolter", "Dual-barreled rapid fire with suppression",
            AbilityType.ACTIVE, TargetType.SINGLE_ENEMY, cooldown=2, range_value=3,
            effect_function=self._storm_bolter_effect
        ))
        
        self.register_ability(Ability(
            "teleport_strike", "Teleport to location and deal damage",
            AbilityType.ACTIVE, TargetType.AREA_ALL, cooldown=6, range_value=8,
            effect_function=self._teleport_strike_effect
        ))
        
        # Ork Abilities
        self.register_ability(Ability(
            "waaagh", "Increases damage and movement for this turn",
            AbilityType.ACTIVE, TargetType.SELF, cooldown=4, range_value=0,
            effect_function=self._waaagh_effect
        ))
        
        self.register_ability(Ability(
            "big_shoota", "Spray attack that can hit multiple enemies",
            AbilityType.ACTIVE, TargetType.AREA_ENEMY, cooldown=3, range_value=3, area_size=2,
            effect_function=self._big_shoota_effect
        ))
        
        self.register_ability(Ability(
            "mob_rule", "Gains bonuses when near other orks",
            AbilityType.PASSIVE, TargetType.SELF, cooldown=0, range_value=0,
            effect_function=self._mob_rule_effect
        ))
        
        # Tau Abilities
        self.register_ability(Ability(
            "pulse_rifle", "High-tech weapon with armor penetration",
            AbilityType.ACTIVE, TargetType.SINGLE_ENEMY, cooldown=1, range_value=4,
            effect_function=self._pulse_rifle_effect
        ))
        
        self.register_ability(Ability(
            "drone_support", "Deploys support drone for assistance",
            AbilityType.ACTIVE, TargetType.NO_TARGET, cooldown=6, range_value=0,
            effect_function=self._drone_support_effect
        ))
        
        self.register_ability(Ability(
            "jetpack_boost", "Enhanced movement and evasion",
            AbilityType.ACTIVE, TargetType.SELF, cooldown=4, range_value=0,
            effect_function=self._jetpack_boost_effect
        ))
        
        # Chaos Marine Abilities
        self.register_ability(Ability(
            "chaos_bolt", "Unpredictable magical attack",
            AbilityType.ACTIVE, TargetType.SINGLE_ENEMY, cooldown=3, range_value=4,
            effect_function=self._chaos_bolt_effect
        ))
        
        self.register_ability(Ability(
            "berserker_rage", "Sacrifices defense for massive damage boost",
            AbilityType.ACTIVE, TargetType.SELF, cooldown=5, range_value=0,
            effect_function=self._berserker_rage_effect
        ))
        
        # Universal Abilities
        self.register_ability(Ability(
            "overwatch", "Defensive stance that allows reaction fire",
            AbilityType.ACTIVE, TargetType.SELF, cooldown=3, range_value=0,
            effect_function=self._overwatch_effect
        ))
        
        self.register_ability(Ability(
            "heal", "Restore health points",
            AbilityType.ACTIVE, TargetType.SINGLE_ALLY, cooldown=4, range_value=2,
            effect_function=self._heal_effect
        ))
        
        self.register_ability(Ability(
            "shield_wall", "Defensive formation that reduces incoming damage",
            AbilityType.ACTIVE, TargetType.AREA_ALLY, cooldown=5, range_value=2, area_size=2,
            effect_function=self._shield_wall_effect
        ))
    
    def register_ability(self, ability: Ability):
        """Register an ability in the system"""
        self.abilities_registry[ability.name] = ability
    
    def get_ability(self, name: str) -> Optional[Ability]:
        """Get ability by name"""
        return self.abilities_registry.get(name)
    
    def create_ability_instance(self, name: str) -> Optional[Ability]:
        """Create a new instance of an ability"""
        base_ability = self.get_ability(name)
        if not base_ability:
            return None
        
        # Create a copy of the ability
        instance = Ability(
            base_ability.name, base_ability.description, base_ability.ability_type,
            base_ability.target_type, base_ability.cooldown, base_ability.range,
            base_ability.area_size, base_ability.effect_function
        )
        return instance
    
    def execute_ability(self, ability_name: str, caster: Dict, target_pos: Tuple[int, int],
                       battle_scene, targets: List[Dict] = None) -> Dict:
        """Execute an ability and return results"""
        ability = self.get_ability(ability_name)
        if not ability or not ability.effect_function:
            return {"success": False, "message": "Unknown ability"}
        
        # Check if ability can be used
        unit_abilities = caster.get("ability_instances", {})
        if ability_name in unit_abilities:
            ability_instance = unit_abilities[ability_name]
            if not ability_instance.can_use():
                return {"success": False, "message": "Ability on cooldown"}
            ability_instance.use()
        
        # Execute the ability effect
        try:
            result = ability.effect_function(caster, target_pos, battle_scene, targets)
            result["ability_name"] = ability_name
            result["success"] = True
            return result
        except Exception as e:
            return {"success": False, "message": f"Ability failed: {str(e)}"}
    
    def tick_all_cooldowns(self, unit: Dict):
        """Tick down all ability cooldowns for a unit"""
        if "ability_instances" in unit:
            for ability_instance in unit["ability_instances"].values():
                ability_instance.tick_cooldown()
    
    # Ability Effect Functions
    def _bolter_fire_effect(self, caster: Dict, target_pos: Tuple[int, int], 
                           battle_scene, targets: List[Dict]) -> Dict:
        """Bolter fire with chance for multiple hits"""
        if not targets:
            return {"message": "No target selected"}
        
        target = targets[0]
        base_damage = caster.get("attack", 10) + 5
        hits = 1
        
        # 30% chance for additional hit
        if random.random() < 0.3:
            hits = 2
            
        total_damage = 0
        for _ in range(hits):
            damage = max(1, base_damage - target.get("defense", 0) // 2)
            damage += random.randint(-2, 3)
            total_damage += damage
        
        target["hp"] = max(0, target["hp"] - total_damage)
        
        hit_text = "hits" if hits > 1 else "hit"
        return {
            "message": f"Bolter fire deals {total_damage} damage ({hits} {hit_text})",
            "damage": total_damage,
            "target": target,
            "effects": ["bolter_rounds"]
        }
    
    def _frag_grenade_effect(self, caster: Dict, target_pos: Tuple[int, int],
                            battle_scene, targets: List[Dict]) -> Dict:
        """Area damage explosion"""
        base_damage = caster.get("attack", 10) + 8
        affected_targets = []
        total_damage = 0
        
        # Get all units in explosion area
        explosion_targets = battle_scene._get_units_in_area(target_pos, 2)
        
        for target in explosion_targets:
            if target in battle_scene.enemy_units:  # Only damage enemies
                damage = max(1, base_damage - target.get("defense", 0) // 3)
                damage += random.randint(-3, 3)
                target["hp"] = max(0, target["hp"] - damage)
                affected_targets.append(target)
                total_damage += damage
        
        return {
            "message": f"Frag grenade explodes for {total_damage} total damage",
            "damage": total_damage,
            "targets": affected_targets,
            "effects": ["explosion", "area_damage"]
        }
    
    def _power_fist_effect(self, caster: Dict, target_pos: Tuple[int, int],
                          battle_scene, targets: List[Dict]) -> Dict:
        """Armor-ignoring melee attack"""
        if not targets:
            return {"message": "No target selected"}
        
        target = targets[0]
        # Power fist ignores armor
        base_damage = caster.get("attack", 10) + 12
        damage = base_damage + random.randint(-2, 5)
        
        target["hp"] = max(0, target["hp"] - damage)
        
        return {
            "message": f"Power fist crushes for {damage} damage!",
            "damage": damage,
            "target": target,
            "effects": ["power_weapon", "armor_ignore"]
        }
    
    def _command_aura_effect(self, caster: Dict, target_pos: Tuple[int, int],
                            battle_scene, targets: List[Dict]) -> Dict:
        """Buff nearby allies"""
        buffed_units = []
        
        # Find allies within range
        for unit in battle_scene.player_units:
            if unit != caster:
                distance = battle_scene._calculate_distance(caster["position"], unit["position"])
                if distance <= 3:
                    # Apply buff
                    if "buffs" not in unit:
                        unit["buffs"] = []
                    
                    buff = {
                        "name": "Command Aura",
                        "attack_bonus": 5,
                        "defense_bonus": 3,
                        "turns_remaining": 3
                    }
                    
                    unit["attack"] += buff["attack_bonus"]
                    unit["defense"] += buff["defense_bonus"]
                    unit["buffs"].append(buff)
                    buffed_units.append(unit)
        
        return {
            "message": f"Command aura buffs {len(buffed_units)} allies",
            "targets": buffed_units,
            "effects": ["buff", "leadership"]
        }
    
    def _waaagh_effect(self, caster: Dict, target_pos: Tuple[int, int],
                      battle_scene, targets: List[Dict]) -> Dict:
        """Ork WAAAGH! ability"""
        # Apply self-buff
        if "buffs" not in caster:
            caster["buffs"] = []
        
        waaagh_buff = {
            "name": "WAAAGH!",
            "attack_bonus": 8,
            "defense_bonus": 0,
            "move_bonus": 2,
            "turns_remaining": 2
        }
        
        caster["attack"] += waaagh_buff["attack_bonus"]
        caster["move_range"] += waaagh_buff["move_bonus"]
        caster["buffs"].append(waaagh_buff)
        
        return {
            "message": "WAAAGH! The ork goes berserk!",
            "target": caster,
            "effects": ["waaagh", "rage"]
        }
    
    def _pulse_rifle_effect(self, caster: Dict, target_pos: Tuple[int, int],
                           battle_scene, targets: List[Dict]) -> Dict:
        """High-tech Tau weapon"""
        if not targets:
            return {"message": "No target selected"}
        
        target = targets[0]
        # Pulse weapons are very effective
        base_damage = caster.get("attack", 10) + 6
        # Armor penetration
        effective_defense = target.get("defense", 0) // 3
        damage = max(1, base_damage - effective_defense)
        damage += random.randint(-1, 4)
        
        target["hp"] = max(0, target["hp"] - damage)
        
        return {
            "message": f"Pulse rifle burns through armor for {damage} damage",
            "damage": damage,
            "target": target,
            "effects": ["pulse_energy", "armor_penetration"]
        }
    
    def _jetpack_boost_effect(self, caster: Dict, target_pos: Tuple[int, int],
                             battle_scene, targets: List[Dict]) -> Dict:
        """Jetpack mobility boost"""
        if "buffs" not in caster:
            caster["buffs"] = []
        
        jetpack_buff = {
            "name": "Jetpack Boost",
            "attack_bonus": 0,
            "defense_bonus": 15,
            "move_bonus": 4,
            "turns_remaining": 2
        }
        
        caster["move_range"] += jetpack_buff["move_bonus"]
        caster["defense"] += jetpack_buff["defense_bonus"]
        caster["buffs"].append(jetpack_buff)
        
        return {
            "message": "Jetpack ignites, enhancing mobility",
            "target": caster,
            "effects": ["jetpack", "mobility"]
        }
    
    def _chaos_bolt_effect(self, caster: Dict, target_pos: Tuple[int, int],
                          battle_scene, targets: List[Dict]) -> Dict:
        """Unpredictable chaos magic"""
        if not targets:
            return {"message": "No target selected"}
        
        target = targets[0]
        
        # Random effects
        chaos_effects = [
            "extra_damage", "healing", "teleport", "confusion", "burn"
        ]
        effect = random.choice(chaos_effects)
        
        base_damage = caster.get("attack", 10) + 4
        
        if effect == "extra_damage":
            damage = base_damage * 2
            message = f"Chaos bolt erupts for massive {damage} damage!"
        elif effect == "healing":
            damage = base_damage // 2
            # Chaos can heal the caster!
            heal_amount = damage
            caster["hp"] = min(caster["max_hp"], caster["hp"] + heal_amount)
            message = f"Chaotic energy heals caster for {heal_amount} and damages target for {damage}"
        else:
            damage = base_damage
            message = f"Chaos bolt deals {damage} damage with {effect} effect"
        
        target["hp"] = max(0, target["hp"] - damage)
        
        return {
            "message": message,
            "damage": damage,
            "target": target,
            "effects": ["chaos", effect]
        }
    
    def _heal_effect(self, caster: Dict, target_pos: Tuple[int, int],
                    battle_scene, targets: List[Dict]) -> Dict:
        """Basic healing ability"""
        if not targets:
            # Self-heal if no target
            targets = [caster]
        
        target = targets[0]
        heal_amount = 25 + random.randint(-5, 10)
        old_hp = target["hp"]
        target["hp"] = min(target["max_hp"], target["hp"] + heal_amount)
        actual_heal = target["hp"] - old_hp
        
        return {
            "message": f"Heals {target['name']} for {actual_heal} HP",
            "healing": actual_heal,
            "target": target,
            "effects": ["heal"]
        }
    
    def _overwatch_effect(self, caster: Dict, target_pos: Tuple[int, int],
                         battle_scene, targets: List[Dict]) -> Dict:
        """Defensive overwatch stance"""
        if "buffs" not in caster:
            caster["buffs"] = []
        
        overwatch_buff = {
            "name": "Overwatch",
            "attack_bonus": 0,
            "defense_bonus": 10,
            "reaction_shots": 1,
            "turns_remaining": 2
        }
        
        caster["defense"] += overwatch_buff["defense_bonus"]
        caster["buffs"].append(overwatch_buff)
        
        return {
            "message": f"{caster['name']} takes overwatch position",
            "target": caster,
            "effects": ["overwatch", "defensive"]
        }

    def _berserker_rage_effect(self, caster: Dict, target_pos: Tuple[int, int],
                               battle_scene, targets: List[Dict]) -> Dict:
        """Khorne Berserker Rage: big attack boost, defense penalty for 2 turns"""
        if "buffs" not in caster:
            caster["buffs"] = []
        buff = {
            "name": "Berserker Rage",
            "attack_bonus": 12,
            "defense_bonus": -6,
            "turns_remaining": 2
        }
        caster["attack"] += buff["attack_bonus"]
        caster["defense"] = max(0, caster.get("defense", 0) + buff["defense_bonus"])
        caster["buffs"].append(buff)
        return {
            "message": f"{caster.get('name','Berserker')} is consumed by rage! (+12 ATK, -6 DEF)",
            "target": caster,
            "effects": ["rage", "bloodlust"]
        }

    def _storm_bolter_effect(self, caster: Dict, target_pos: Tuple[int, int],
                             battle_scene, targets: List[Dict]) -> Dict:
        """Storm bolter: 2-3 rapid hits on a single target"""
        if not targets:
            return {"message": "No target selected"}
        target = targets[0]
        base_damage = caster.get("attack", 10) + 4
        hits = 2 + (1 if random.random() < 0.35 else 0)
        total_damage = 0
        for _ in range(hits):
            dmg = max(1, base_damage - target.get("defense", 0) // 2)
            dmg += random.randint(-2, 3)
            total_damage += dmg
        target["hp"] = max(0, target["hp"] - total_damage)
        return {
            "message": f"Storm bolter tears through for {total_damage} damage ({hits} shots)",
            "damage": total_damage,
            "target": target,
            "effects": ["storm_bolter", "rapid_fire"]
        }

    def _teleport_strike_effect(self, caster: Dict, target_pos: Tuple[int, int],
                                battle_scene, targets: List[Dict]) -> Dict:
        """Teleport to a location and deal small area damage around arrival"""
        grid_w, grid_h = battle_scene.grid_size
        tx, ty = target_pos
        # Validate destination
        if not (0 <= tx < grid_w and 0 <= ty < grid_h):
            return {"message": "Teleport failed: out of bounds"}
        if battle_scene.grid[tx][ty] is not None:
            return {"message": "Teleport failed: destination occupied"}
        # Move caster (assume 1x1 for safety)
        ox, oy = caster.get("position", (0, 0))
        if 0 <= ox < grid_w and 0 <= oy < grid_h:
            if battle_scene.grid[ox][oy] == caster:
                battle_scene.grid[ox][oy] = None
        caster["position"] = (tx, ty)
        battle_scene.grid[tx][ty] = caster
        # Area damage (Manhattan radius 1)
        total_damage = 0
        affected = []
        base_damage = max(5, caster.get("attack", 10) // 2)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if abs(dx) + abs(dy) != 1:
                    continue
                nx, ny = tx + dx, ty + dy
                if 0 <= nx < grid_w and 0 <= ny < grid_h:
                    unit = battle_scene.grid[nx][ny]
                    if unit in getattr(battle_scene, 'enemy_units', []):
                        dmg = base_damage + random.randint(-2, 3)
                        unit["hp"] = max(0, unit["hp"] - dmg)
                        total_damage += dmg
                        affected.append(unit)
        return {
            "message": f"Teleports and strikes, dealing {total_damage} area damage",
            "damage": total_damage,
            "targets": affected,
            "effects": ["teleport", "area_blast"]
        }

    def _big_shoota_effect(self, caster: Dict, target_pos: Tuple[int, int],
                           battle_scene, targets: List[Dict]) -> Dict:
        """Spray of shots hitting multiple enemies near target position"""
        total_damage = 0
        affected = []
        # Prefer engine helper if available
        try:
            area_targets = battle_scene._get_units_in_area(target_pos, 2)
        except Exception:
            area_targets = []
            cx, cy = target_pos
            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    if abs(dx) + abs(dy) <= 2:
                        nx, ny = cx + dx, cy + dy
                        if 0 <= nx < battle_scene.grid_size[0] and 0 <= ny < battle_scene.grid_size[1]:
                            u = battle_scene.grid[nx][ny]
                            if u is not None:
                                area_targets.append(u)
        for unit in area_targets:
            if unit in getattr(battle_scene, 'enemy_units', []):
                dmg = max(1, caster.get("attack", 10) - unit.get("defense", 0) // 3)
                dmg += random.randint(-3, 4)
                unit["hp"] = max(0, unit["hp"] - dmg)
                total_damage += dmg
                affected.append(unit)
        return {
            "message": f"Big Shoota sprays the area for {total_damage} total damage",
            "damage": total_damage,
            "targets": affected,
            "effects": ["spray", "area"]
        }

    def _mob_rule_effect(self, caster: Dict, target_pos: Tuple[int, int],
                         battle_scene, targets: List[Dict]) -> Dict:
        """Gain bonuses when near other ork allies (passive cast returns snapshot)"""
        # Count nearby ork allies within 2 tiles
        allies_near = 0
        cx, cy = caster.get("position", (0, 0))
        for unit in getattr(battle_scene, 'player_units', []):
            if unit is caster:
                continue
            if unit.get("faction") == "orks":
                dist = abs(unit["position"][0] - cx) + abs(unit["position"][1] - cy)
                if dist <= 2:
                    allies_near += 1
        bonus = min(5, allies_near)  # cap bonus
        if "buffs" not in caster:
            caster["buffs"] = []
        buff = {
            "name": "Mob Rule",
            "attack_bonus": bonus,
            "defense_bonus": max(0, bonus - 2),
            "turns_remaining": 2
        }
        caster["attack"] += buff["attack_bonus"]
        caster["defense"] += buff["defense_bonus"]
        caster["buffs"].append(buff)
        return {
            "message": f"Mob Rule! Gains +{buff['attack_bonus']} ATK, +{buff['defense_bonus']} DEF",
            "target": caster,
            "effects": ["mob_rule", "buff"]
        }

    def _drone_support_effect(self, caster: Dict, target_pos: Tuple[int, int],
                              battle_scene, targets: List[Dict]) -> Dict:
        """Call in a support drone: grant defensive buffs for a few turns"""
        if "buffs" not in caster:
            caster["buffs"] = []
        buff = {
            "name": "Drone Support",
            "attack_bonus": 0,
            "defense_bonus": 12,
            "turns_remaining": 3
        }
        caster["defense"] += buff["defense_bonus"]
        caster["buffs"].append(buff)
        return {
            "message": "Support drone deployed: defensive systems online",
            "target": caster,
            "effects": ["drone", "shield"]
        }

    def _shield_wall_effect(self, caster: Dict, target_pos: Tuple[int, int],
                            battle_scene, targets: List[Dict]) -> Dict:
        """Grant nearby allies increased defense for a short duration"""
        buffed = []
        try:
            allies = battle_scene._get_units_in_area(target_pos, 2)
        except Exception:
            allies = []
            cx, cy = target_pos
            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    if abs(dx) + abs(dy) <= 2:
                        nx, ny = cx + dx, cy + dy
                        if 0 <= nx < battle_scene.grid_size[0] and 0 <= ny < battle_scene.grid_size[1]:
                            u = battle_scene.grid[nx][ny]
                            if u is not None:
                                allies.append(u)
        for unit in allies:
            if unit in getattr(battle_scene, 'player_units', []):
                if "buffs" not in unit:
                    unit["buffs"] = []
                buff = {
                    "name": "Shield Wall",
                    "attack_bonus": 0,
                    "defense_bonus": 8,
                    "turns_remaining": 2
                }
                unit["defense"] += buff["defense_bonus"]
                unit["buffs"].append(buff)
                buffed.append(unit)
        return {
            "message": f"Shield Wall formed: {len(buffed)} allies fortified",
            "targets": buffed,
            "effects": ["shield", "formation"]
        }
