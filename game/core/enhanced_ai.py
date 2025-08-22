"""
Enhanced AI System
Advanced artificial intelligence for faction-specific tactical behaviors
"""
import random
import math
import time
from typing import Dict, List, Tuple, Optional
from enum import Enum
from game.core.cache_manager import cache_manager
from game.core.spatial_partitioning import collision_detector

class AIPersonality(Enum):
    AGGRESSIVE = "aggressive"
    DEFENSIVE = "defensive"
    TACTICAL = "tactical"
    BERSERKER = "berserker"
    CAUTIOUS = "cautious"

class TacticalAI:
    """Advanced AI system with faction-specific behaviors and tactical decision making"""
    
    def __init__(self):
        self.faction_personalities = {
            "space_marines": AIPersonality.TACTICAL,
            "chaos_marines": AIPersonality.AGGRESSIVE,
            "orks": AIPersonality.BERSERKER,
            "tau": AIPersonality.CAUTIOUS,
            "eldar": AIPersonality.TACTICAL,
            "necrons": AIPersonality.DEFENSIVE
        }
        
        self.faction_priorities = {
            "space_marines": {"target_priority": "strongest", "formation": "coordinated"},
            "chaos_marines": {"target_priority": "weakest", "formation": "scattered"},
            "orks": {"target_priority": "closest", "formation": "mob"},
            "tau": {"target_priority": "optimal_range", "formation": "firing_line"},
            "eldar": {"target_priority": "tactical", "formation": "mobile"},
            "necrons": {"target_priority": "methodical", "formation": "phalanx"}
        }
    
    def execute_ai_turn(self, battle_scene, enemy_units: List[Dict], 
                       player_units: List[Dict]) -> List[Dict]:
        """Execute AI turn with enhanced tactical decision making"""
        if not enemy_units or not player_units:
            return []
        
        actions_taken = []
        
        # Group units by faction for coordinated behavior
        faction_groups = self._group_units_by_faction(enemy_units)
        
        for faction, units in faction_groups.items():
            personality = self.faction_personalities.get(faction, AIPersonality.TACTICAL)
            faction_actions = self._execute_faction_strategy(
                battle_scene, faction, units, player_units, personality
            )
            actions_taken.extend(faction_actions)
        
        return actions_taken
    
    def _group_units_by_faction(self, units: List[Dict]) -> Dict[str, List[Dict]]:
        """Group units by their faction"""
        groups = {}
        for unit in units:
            faction = unit.get("faction", "unknown")
            if faction not in groups:
                groups[faction] = []
            groups[faction].append(unit)
        return groups
    
    def _execute_faction_strategy(self, battle_scene, faction: str, units: List[Dict], 
                                player_units: List[Dict], personality: AIPersonality) -> List[Dict]:
        """Execute faction-specific strategy"""
        actions = []
        
        if faction == "space_marines":
            actions = self._space_marine_tactics(battle_scene, units, player_units)
        elif faction == "orks":
            actions = self._ork_tactics(battle_scene, units, player_units)
        elif faction == "tau":
            actions = self._tau_tactics(battle_scene, units, player_units)
        elif faction == "chaos_marines":
            actions = self._chaos_tactics(battle_scene, units, player_units)
        else:
            actions = self._default_tactics(battle_scene, units, player_units, personality)
        
        return actions
    
    def _space_marine_tactics(self, battle_scene, units: List[Dict], 
                            player_units: List[Dict]) -> List[Dict]:
        """Space Marine tactical doctrine: Coordinated, methodical advance"""
        actions = []
        
        # Prioritize supporting each other and focusing fire
        for unit in units:
            action = self._calculate_tactical_action(battle_scene, unit, player_units, units)
            
            # Space Marines prefer to stay in mutual support range
            if action["type"] == "move":
                # Check if move keeps unit in support range of allies
                action = self._adjust_for_mutual_support(action, unit, units, battle_scene)
            
            actions.append(action)
        
        return actions
    
    def _ork_tactics(self, battle_scene, units: List[Dict], 
                   player_units: List[Dict]) -> List[Dict]:
        """Ork tactics: Aggressive charge, WAAAGH! behavior"""
        actions = []
        
        for unit in units:
            # Orks always try to close distance and attack
            closest_enemy = self._find_closest_enemy(unit, player_units)
            
            if closest_enemy:
                distance = self._calculate_distance(unit["position"], closest_enemy["position"])
                
                if distance <= unit.get("attack_range", 1):
                    # In attack range - ATTACK!
                    action = {
                        "type": "attack",
                        "unit": unit,
                        "target": closest_enemy,
                        "position": closest_enemy["position"]
                    }
                else:
                    # Move towards enemy aggressively
                    move_pos = self._calculate_aggressive_move(
                        battle_scene, unit, closest_enemy["position"]
                    )
                    action = {
                        "type": "move", 
                        "unit": unit,
                        "from": unit["position"],
                        "to": move_pos
                    }
                
                actions.append(action)
        
        return actions
    
    def _tau_tactics(self, battle_scene, units: List[Dict], 
                   player_units: List[Dict]) -> List[Dict]:
        """Tau tactics: Maintain optimal firing range, avoid close combat"""
        actions = []
        
        for unit in units:
            optimal_range = unit.get("attack_range", 2)
            closest_enemy = self._find_closest_enemy(unit, player_units)
            
            if closest_enemy:
                distance = self._calculate_distance(unit["position"], closest_enemy["position"])
                
                if distance == optimal_range:
                    # Perfect range - fire!
                    action = {
                        "type": "attack",
                        "unit": unit, 
                        "target": closest_enemy,
                        "position": closest_enemy["position"]
                    }
                elif distance < optimal_range:
                    # Too close - fall back
                    retreat_pos = self._calculate_retreat_position(
                        battle_scene, unit, closest_enemy["position"], optimal_range
                    )
                    action = {
                        "type": "move",
                        "unit": unit,
                        "from": unit["position"], 
                        "to": retreat_pos
                    }
                else:
                    # Too far - advance to optimal range
                    advance_pos = self._calculate_advance_to_range(
                        battle_scene, unit, closest_enemy["position"], optimal_range
                    )
                    action = {
                        "type": "move",
                        "unit": unit,
                        "from": unit["position"],
                        "to": advance_pos
                    }
                
                actions.append(action)
        
        return actions
    
    def _chaos_tactics(self, battle_scene, units: List[Dict], 
                     player_units: List[Dict]) -> List[Dict]:
        """Chaos tactics: Unpredictable, focus on causing maximum damage"""
        actions = []
        
        for unit in units:
            # 30% chance of chaotic behavior
            if random.random() < 0.3:
                # Chaotic action - target random enemy or use special ability
                action = self._calculate_chaotic_action(battle_scene, unit, player_units)
            else:
                # Standard aggressive action
                action = self._calculate_aggressive_action(battle_scene, unit, player_units)
            
            actions.append(action)
        
        return actions
    
    def _default_tactics(self, battle_scene, units: List[Dict], player_units: List[Dict], 
                       personality: AIPersonality) -> List[Dict]:
        """Default tactical behavior based on personality"""
        actions = []
        
        for unit in units:
            if personality == AIPersonality.AGGRESSIVE:
                action = self._calculate_aggressive_action(battle_scene, unit, player_units)
            elif personality == AIPersonality.DEFENSIVE:
                action = self._calculate_defensive_action(battle_scene, unit, player_units)
            elif personality == AIPersonality.CAUTIOUS:
                action = self._calculate_cautious_action(battle_scene, unit, player_units)
            else:  # TACTICAL
                action = self._calculate_tactical_action(battle_scene, unit, player_units, units)
            
            actions.append(action)
        
        return actions
    
    def _calculate_tactical_action(self, battle_scene, unit: Dict, enemies: List[Dict],
                                 allies: List[Dict]) -> Dict:
        """Calculate best tactical action considering multiple factors with caching"""
        # Create cache key based on unit state and battlefield situation
        unit_id = unit.get("id", unit.get("instance_id", "unknown"))
        enemy_ids = tuple(sorted(e.get("id", e.get("instance_id", str(i))) for i, e in enumerate(enemies)))
        cache_key = f"tactical_{unit_id}_{unit['position']}_{enemy_ids}_{len(allies)}"

        # Try cache first
        cached_decision = cache_manager.get_ai_decision(cache_key)
        if cached_decision is not None:
            return cached_decision

        # Calculate tactical action (expensive computation)
        # Analyze battlefield situation
        threat_map = self._create_threat_map(battle_scene, enemies)
        priority_targets = self._prioritize_targets(unit, enemies)

        best_action = None
        best_score = -1

        # Evaluate attack options
        for target in priority_targets[:3]:  # Consider top 3 targets
            distance = self._calculate_distance(unit["position"], target["position"])
            if distance <= unit.get("attack_range", 1):
                score = self._score_attack_action(unit, target, threat_map)
                if score > best_score:
                    best_score = score
                    best_action = {
                        "type": "attack",
                        "unit": unit,
                        "target": target,
                        "position": target["position"],
                        "score": score
                    }

        # Evaluate movement options if no good attack
        if best_action is None:
            move_options = self._get_tactical_move_options(battle_scene, unit, enemies, allies)
            for move_pos in move_options[:5]:  # Consider top 5 moves
                score = self._score_move_action(unit, move_pos, enemies, threat_map)
                if score > best_score:
                    best_score = score
                    best_action = {
                        "type": "move",
                        "unit": unit,
                        "from": unit["position"],
                        "to": move_pos,
                        "score": score
                    }

        # Fallback to simple behavior
        if best_action is None:
            best_action = self._calculate_aggressive_action(battle_scene, unit, enemies)

        # Cache the result
        cache_manager.set_ai_decision(cache_key, best_action)
        return best_action
    
    def _create_threat_map(self, battle_scene, enemies: List[Dict]) -> Dict:
        """Create a map of threatened positions"""
        threat_map = {}
        grid_size = battle_scene.grid_size
        
        for enemy in enemies:
            attack_range = enemy.get("attack_range", 1)
            pos = enemy["position"]
            threat_level = enemy.get("attack", 10)
            
            # Mark threatened positions
            for dx in range(-attack_range, attack_range + 1):
                for dy in range(-attack_range, attack_range + 1):
                    if abs(dx) + abs(dy) <= attack_range:
                        threat_pos = (pos[0] + dx, pos[1] + dy)
                        if (0 <= threat_pos[0] < grid_size[0] and 
                            0 <= threat_pos[1] < grid_size[1]):
                            threat_map[threat_pos] = threat_map.get(threat_pos, 0) + threat_level
        
        return threat_map
    
    def _prioritize_targets(self, unit: Dict, enemies: List[Dict]) -> List[Dict]:
        """Prioritize targets based on threat and opportunity"""
        def target_score(enemy):
            distance = self._calculate_distance(unit["position"], enemy["position"])
            threat = enemy.get("attack", 0) / max(enemy.get("hp", 1), 1)  # Threat per HP
            vulnerability = 1.0 / max(enemy.get("hp", 1), 1)  # How easy to kill
            
            # Closer enemies are generally higher priority
            distance_factor = 1.0 / max(distance, 1)
            
            return threat * 0.4 + vulnerability * 0.4 + distance_factor * 0.2
        
        return sorted(enemies, key=target_score, reverse=True)
    
    def _score_attack_action(self, unit: Dict, target: Dict, threat_map: Dict) -> float:
        """Score an attack action"""
        base_score = 50  # Base attack score
        
        # Damage potential
        expected_damage = max(1, unit.get("attack", 10) - target.get("defense", 0) // 2)
        damage_score = min(expected_damage, target.get("hp", 1)) * 10
        
        # Target priority
        target_value = target.get("attack", 10) + target.get("hp", 10)
        priority_score = target_value * 0.1
        
        # Safety (lower is better for safety, but we want some risk-taking)
        unit_pos = unit["position"]
        threat_level = threat_map.get(unit_pos, 0)
        safety_score = -threat_level * 0.1
        
        return base_score + damage_score + priority_score + safety_score
    
    def _score_move_action(self, unit: Dict, move_pos: Tuple[int, int], 
                         enemies: List[Dict], threat_map: Dict) -> float:
        """Score a movement action"""
        base_score = 20  # Base move score
        
        # Distance to nearest enemy (closer is often better)
        min_distance = min(self._calculate_distance(move_pos, enemy["position"]) 
                          for enemy in enemies)
        distance_score = 30 / max(min_distance, 1)
        
        # Safety at new position
        threat_level = threat_map.get(move_pos, 0)
        safety_score = -threat_level * 0.2
        
        # Attack opportunity from new position
        attack_opportunities = sum(1 for enemy in enemies 
                                 if self._calculate_distance(move_pos, enemy["position"]) 
                                 <= unit.get("attack_range", 1))
        opportunity_score = attack_opportunities * 15
        
        return base_score + distance_score + safety_score + opportunity_score
    
    def _get_tactical_move_options(self, battle_scene, unit: Dict, enemies: List[Dict], 
                                 allies: List[Dict]) -> List[Tuple[int, int]]:
        """Get available movement positions for tactical consideration"""
        move_range = unit.get("move_range", 2)
        start_pos = unit["position"]
        
        # Get all possible moves (simplified)
        moves = []
        for dx in range(-move_range, move_range + 1):
            for dy in range(-move_range, move_range + 1):
                if abs(dx) + abs(dy) <= move_range:
                    new_pos = (start_pos[0] + dx, start_pos[1] + dy)
                    if (0 <= new_pos[0] < battle_scene.grid_size[0] and 
                        0 <= new_pos[1] < battle_scene.grid_size[1]):
                        # Check if position is free
                        if battle_scene.grid[new_pos[0]][new_pos[1]] is None:
                            moves.append(new_pos)
        
        return moves[:10]  # Limit for performance
    
    def _calculate_aggressive_action(self, battle_scene, unit: Dict, 
                                  enemies: List[Dict]) -> Dict:
        """Calculate aggressive action - attack closest or move to attack"""
        closest_enemy = self._find_closest_enemy(unit, enemies)
        
        if closest_enemy:
            distance = self._calculate_distance(unit["position"], closest_enemy["position"])
            
            if distance <= unit.get("attack_range", 1):
                return {
                    "type": "attack",
                    "unit": unit,
                    "target": closest_enemy,
                    "position": closest_enemy["position"]
                }
            else:
                move_pos = self._calculate_aggressive_move(battle_scene, unit, closest_enemy["position"])
                return {
                    "type": "move",
                    "unit": unit,
                    "from": unit["position"],
                    "to": move_pos
                }
        
        return {"type": "wait", "unit": unit}
    
    def _calculate_defensive_action(self, battle_scene, unit: Dict, 
                                  enemies: List[Dict]) -> Dict:
        """Calculate defensive action - maintain distance and support"""
        # Find most threatening enemy
        most_threatening = max(enemies, key=lambda e: e.get("attack", 0)) if enemies else None
        
        if most_threatening:
            distance = self._calculate_distance(unit["position"], most_threatening["position"])
            safe_distance = unit.get("attack_range", 1) + 1
            
            if distance <= safe_distance:
                # Too close, retreat
                retreat_pos = self._calculate_retreat_position(
                    battle_scene, unit, most_threatening["position"], safe_distance + 1
                )
                return {
                    "type": "move",
                    "unit": unit,
                    "from": unit["position"],
                    "to": retreat_pos
                }
            elif distance <= unit.get("attack_range", 1):
                # Good distance, attack
                return {
                    "type": "attack",
                    "unit": unit,
                    "target": most_threatening,
                    "position": most_threatening["position"]
                }
        
        return {"type": "wait", "unit": unit}
    
    def _calculate_cautious_action(self, battle_scene, unit: Dict, 
                                 enemies: List[Dict]) -> Dict:
        """Calculate cautious action - only attack when advantageous"""
        # Only attack if unit has clear advantage
        for enemy in enemies:
            distance = self._calculate_distance(unit["position"], enemy["position"])
            if distance <= unit.get("attack_range", 1):
                # Check if this is a good matchup
                unit_power = unit.get("attack", 10) + unit.get("hp", 10)
                enemy_power = enemy.get("attack", 10) + enemy.get("hp", 10)
                
                if unit_power > enemy_power * 1.2:  # 20% advantage required
                    return {
                        "type": "attack",
                        "unit": unit,
                        "target": enemy,
                        "position": enemy["position"]
                    }
        
        # No good attacks, move defensively
        return self._calculate_defensive_action(battle_scene, unit, enemies)
    
    def _calculate_chaotic_action(self, battle_scene, unit: Dict, 
                                enemies: List[Dict]) -> Dict:
        """Calculate chaotic/unpredictable action"""
        action_types = ["aggressive", "random_target", "special_ability"]
        chosen_type = random.choice(action_types)
        
        if chosen_type == "random_target" and enemies:
            # Attack random enemy in range
            targets_in_range = [e for e in enemies 
                              if self._calculate_distance(unit["position"], e["position"]) 
                              <= unit.get("attack_range", 1)]
            if targets_in_range:
                target = random.choice(targets_in_range)
                return {
                    "type": "attack",
                    "unit": unit,
                    "target": target,
                    "position": target["position"]
                }
        
        # Fallback to aggressive
        return self._calculate_aggressive_action(battle_scene, unit, enemies)
    
    def _find_closest_enemy(self, unit: Dict, enemies: List[Dict]) -> Optional[Dict]:
        """Find the closest enemy to the unit using spatial partitioning optimization"""
        if not enemies:
            return None

        # Try to use optimized collision detection
        try:
            return collision_detector.find_closest_unit(enemies, unit["position"])
        except Exception:
            # Fallback to original method if spatial grid is not available
            unit_pos = unit["position"]
            return min(enemies, key=lambda e: self._calculate_distance(unit_pos, e["position"]))
    
    def _calculate_distance(self, pos1: Tuple[int, int], pos2: Tuple[int, int]) -> int:
        """Calculate Manhattan distance between two positions with caching"""
        # Try cache first
        cached_distance = cache_manager.get_distance(pos1, pos2)
        if cached_distance is not None:
            return int(cached_distance)

        # Calculate and cache
        distance = abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])
        cache_manager.set_distance(pos1, pos2, float(distance))
        return distance
    
    def _calculate_aggressive_move(self, battle_scene, unit: Dict, 
                                 target_pos: Tuple[int, int]) -> Tuple[int, int]:
        """Calculate movement towards target"""
        current_pos = unit["position"]
        move_range = unit.get("move_range", 2)
        
        # Simple movement towards target
        dx = target_pos[0] - current_pos[0]
        dy = target_pos[1] - current_pos[1]
        
        # Normalize to move_range
        if abs(dx) > move_range:
            dx = move_range if dx > 0 else -move_range
        if abs(dy) > move_range:
            dy = move_range if dy > 0 else -move_range
        
        new_pos = (current_pos[0] + dx, current_pos[1] + dy)
        
        # Ensure within bounds and not occupied
        new_pos = self._validate_position(battle_scene, new_pos)
        
        return new_pos if new_pos else current_pos
    
    def _calculate_retreat_position(self, battle_scene, unit: Dict, 
                                  threat_pos: Tuple[int, int], 
                                  desired_distance: int) -> Tuple[int, int]:
        """Calculate retreat position away from threat"""
        current_pos = unit["position"]
        move_range = unit.get("move_range", 2)
        
        # Move away from threat
        dx = current_pos[0] - threat_pos[0]
        dy = current_pos[1] - threat_pos[1]
        
        # Normalize and extend
        if dx != 0:
            dx = move_range if dx > 0 else -move_range
        if dy != 0:
            dy = move_range if dy > 0 else -move_range
        
        new_pos = (current_pos[0] + dx, current_pos[1] + dy)
        new_pos = self._validate_position(battle_scene, new_pos)
        
        return new_pos if new_pos else current_pos
    
    def _calculate_advance_to_range(self, battle_scene, unit: Dict, 
                                  target_pos: Tuple[int, int], 
                                  desired_range: int) -> Tuple[int, int]:
        """Calculate position to maintain desired range from target"""
        current_pos = unit["position"]
        move_range = unit.get("move_range", 2)
        
        current_distance = self._calculate_distance(current_pos, target_pos)
        
        if current_distance > desired_range:
            # Move closer
            return self._calculate_aggressive_move(battle_scene, unit, target_pos)
        elif current_distance < desired_range:
            # Move away
            return self._calculate_retreat_position(battle_scene, unit, target_pos, desired_range)
        else:
            # Perfect distance, don't move
            return current_pos
    
    def _validate_position(self, battle_scene, pos: Tuple[int, int]) -> Optional[Tuple[int, int]]:
        """Validate that a position is within bounds and unoccupied"""
        x, y = pos
        
        if (0 <= x < battle_scene.grid_size[0] and 
            0 <= y < battle_scene.grid_size[1] and
            battle_scene.grid[x][y] is None):
            return pos
        
        return None
    
    def _adjust_for_mutual_support(self, action: Dict, unit: Dict, 
                                 allies: List[Dict], battle_scene) -> Dict:
        """Adjust movement to maintain mutual support with allies"""
        if action["type"] != "move":
            return action
        
        new_pos = action["to"]
        support_range = 3  # Units prefer to stay within 3 tiles of allies
        
        # Check if new position maintains support
        allies_in_support = sum(1 for ally in allies 
                               if ally != unit and 
                               self._calculate_distance(new_pos, ally["position"]) <= support_range)
        
        # If no allies in support range, try to find a better position
        if allies_in_support == 0 and allies:
            # Find position that maintains support
            for ally in allies[:2]:  # Check first 2 allies
                for distance in range(1, support_range + 1):
                    for dx in range(-distance, distance + 1):
                        for dy in range(-distance, distance + 1):
                            if abs(dx) + abs(dy) == distance:
                                candidate_pos = (ally["position"][0] + dx, ally["position"][1] + dy)
                                if self._validate_position(battle_scene, candidate_pos):
                                    action["to"] = candidate_pos
                                    return action
        
        return action
