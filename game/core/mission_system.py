"""
Mission System Module
Enhanced mission generation and management with varied objectives
"""
import random
from typing import Dict, List, Tuple, Optional
from enum import Enum

class MissionType(Enum):
    ASSAULT = "assault"
    DEFEND = "defend"
    ESCORT = "escort"
    SABOTAGE = "sabotage"
    EXTRACTION = "extraction"
    SURVIVAL = "survival"
    CAPTURE = "capture"
    ASSASSINATION = "assassination"

class MissionObjective:
    """Individual mission objective"""
    
    def __init__(self, name: str, description: str, objective_type: str, 
                 target_value: int = 1, is_primary: bool = True):
        self.name = name
        self.description = description
        self.objective_type = objective_type
        self.target_value = target_value
        self.current_value = 0
        self.is_primary = is_primary
        self.completed = False
    
    def update_progress(self, amount: int = 1):
        """Update objective progress"""
        self.current_value = min(self.target_value, self.current_value + amount)
        if self.current_value >= self.target_value:
            self.completed = True
    
    def get_progress_text(self) -> str:
        """Get progress as text"""
        return f"{self.current_value}/{self.target_value}"

class Mission:
    """Complete mission definition"""
    
    def __init__(self, name: str, description: str, mission_type: MissionType,
                 difficulty: str, player_faction: str, enemy_faction: str):
        self.id = f"{mission_type.value}_{random.randint(1000, 9999)}"
        self.name = name
        self.description = description
        self.mission_type = mission_type
        self.difficulty = difficulty
        self.player_faction = player_faction
        self.enemy_faction = enemy_faction
        
        # Mission parameters
        self.objectives: List[MissionObjective] = []
        self.turn_limit = 0
        self.deployment_zone_player = (0, 3)  # x-coordinate range
        self.deployment_zone_enemy = (8, 11)
        self.special_rules = []
        self.rewards = {}
        
        # Victory conditions
        self.victory_points_needed = 3
        self.can_win_by_elimination = True
        
        # Mission state
        self.status = "active"  # active, completed, failed
        self.victory_points = 0
        self.turns_elapsed = 0
    
    def add_objective(self, objective: MissionObjective):
        """Add an objective to the mission"""
        self.objectives.append(objective)
    
    def check_victory_conditions(self, battle_scene) -> Optional[str]:
        """Check if victory conditions are met"""
        # Check primary objectives
        primary_completed = all(obj.completed for obj in self.objectives if obj.is_primary)
        
        if primary_completed:
            return "victory"
        
        # Check elimination victory
        if self.can_win_by_elimination and not battle_scene.enemy_units:
            return "victory"
        
        # Check defeat conditions
        if not battle_scene.player_units:
            return "defeat"
        
        # Check turn limit
        if self.turn_limit > 0 and self.turns_elapsed >= self.turn_limit:
            if self.victory_points >= self.victory_points_needed:
                return "victory"
            else:
                return "defeat"
        
        return None  # Mission continues
    
    def on_turn_end(self):
        """Called at the end of each turn"""
        self.turns_elapsed += 1
    
    def on_unit_destroyed(self, unit: Dict, destroyer: Dict):
        """Called when a unit is destroyed"""
        # Update kill objectives
        for obj in self.objectives:
            if obj.objective_type == "eliminate" and not obj.completed:
                if unit in destroyer.get("enemy_units", []):
                    obj.update_progress()
    
    def on_position_reached(self, unit: Dict, position: Tuple[int, int]):
        """Called when a unit reaches a specific position"""
        # Update movement/capture objectives
        for obj in self.objectives:
            if obj.objective_type == "reach" and not obj.completed:
                # Check if this is the right position (would need to store target positions)
                obj.update_progress()
    
    def get_mission_briefing(self) -> str:
        """Get full mission briefing text"""
        briefing = f"MISSION: {self.name}\n\n"
        briefing += f"DIFFICULTY: {self.difficulty.upper()}\n"
        briefing += f"ENEMY FACTION: {self.enemy_faction.upper()}\n\n"
        briefing += f"BRIEFING:\n{self.description}\n\n"
        
        briefing += "OBJECTIVES:\n"
        for i, obj in enumerate(self.objectives, 1):
            status = "✓" if obj.completed else "○"
            obj_type = "PRIMARY" if obj.is_primary else "SECONDARY"
            briefing += f"{status} {obj_type}: {obj.name}\n"
            briefing += f"   {obj.description} ({obj.get_progress_text()})\n"
        
        if self.turn_limit > 0:
            briefing += f"\nTIME LIMIT: {self.turn_limit} turns\n"
        
        if self.special_rules:
            briefing += f"\nSPECIAL RULES:\n"
            for rule in self.special_rules:
                briefing += f"• {rule}\n"
        
        return briefing

class MissionGenerator:
    """Generates missions dynamically"""
    
    def __init__(self):
        self.faction_enemies = {
            "space_marines": ["orks", "chaos_marines", "necrons"],
            "tau": ["orks", "space_marines", "necrons"],
            "eldar": ["chaos_marines", "necrons", "orks"],
            "chaos_marines": ["space_marines", "eldar", "tau"],
            "orks": ["space_marines", "tau", "eldar"],
            "necrons": ["space_marines", "tau", "eldar"]
        }
        
        self.mission_templates = self._initialize_mission_templates()
    
    def _initialize_mission_templates(self) -> Dict:
        """Initialize mission templates"""
        return {
            MissionType.ASSAULT: {
                "names": [
                    "Frontal Assault", "Storm the Gates", "Breach and Clear",
                    "Overwhelming Force", "Surgical Strike"
                ],
                "descriptions": [
                    "Enemy forces have fortified their position. Break their defenses and eliminate all resistance.",
                    "Intelligence indicates a weak point in enemy lines. Strike hard and fast.",
                    "The enemy must be rooted out of their stronghold. Leave none standing."
                ]
            },
            MissionType.DEFEND: {
                "names": [
                    "Hold the Line", "Last Stand", "Defensive Position",
                    "Fortress Siege", "Rearguard Action"
                ],
                "descriptions": [
                    "Enemy forces approach your position. Hold them off until reinforcements arrive.",
                    "You are outnumbered but well-positioned. Make them pay for every inch.",
                    "This position is critical to our strategy. It must not fall."
                ]
            },
            MissionType.ESCORT: {
                "names": [
                    "Safe Passage", "VIP Protection", "Convoy Duty",
                    "Extraction Mission", "Shepherd's Watch"
                ],
                "descriptions": [
                    "Valuable cargo must reach its destination safely. Protect it at all costs.",
                    "A high-priority individual needs escort through hostile territory.",
                    "The convoy contains critical supplies for the war effort."
                ]
            },
            MissionType.SABOTAGE: {
                "names": [
                    "Demolition Run", "Behind Enemy Lines", "Covert Operation",
                    "Disruption Mission", "Silent Strike"
                ],
                "descriptions": [
                    "Destroy the enemy's strategic assets to cripple their war machine.",
                    "Infiltrate their base and plant explosives on key targets.",
                    "Their supply lines must be severed. Make it look like an accident."
                ]
            },
            MissionType.EXTRACTION: {
                "names": [
                    "Hot Extraction", "Rescue Mission", "Behind Enemy Lines",
                    "Retrieval Operation", "Danger Close"
                ],
                "descriptions": [
                    "Our forces are trapped behind enemy lines. Get them out alive.",
                    "Critical intelligence has been secured. Extract the team immediately.",
                    "The situation has gone bad. Extract all personnel now."
                ]
            },
            MissionType.SURVIVAL: {
                "names": [
                    "Endurance Test", "Wave Defense", "Holdout",
                    "Endless War", "Against All Odds"
                ],
                "descriptions": [
                    "Enemy waves keep coming. See how long you can survive.",
                    "Reinforcements are delayed. Hold position as long as possible.",
                    "You are surrounded. Fight until the last warrior stands."
                ]
            },
            MissionType.CAPTURE: {
                "names": [
                    "Seize and Control", "Territory Grab", "Strategic Points",
                    "Area Denial", "Tactical Superiority"
                ],
                "descriptions": [
                    "Control key points on the battlefield to achieve victory.",
                    "Capture and hold strategic locations to dominate the area.",
                    "The battlefield is marked by important tactical positions."
                ]
            },
            MissionType.ASSASSINATION: {
                "names": [
                    "Eliminate Target", "Precision Strike", "Decapitation",
                    "High Value Target", "Silent Death"
                ],
                "descriptions": [
                    "A high-ranking enemy officer must be eliminated. Make it count.",
                    "Their leader's death will shatter enemy morale. Find and kill them.",
                    "Remove the head and the body will follow. Target their commander."
                ]
            }
        }
    
    def generate_mission(self, player_faction: str, difficulty: str = "normal",
                        mission_type: MissionType = None) -> Mission:
        """Generate a random mission"""
        
        # Select mission type
        if mission_type is None:
            mission_type = random.choice(list(MissionType))
        
        # Select enemy faction
        possible_enemies = self.faction_enemies.get(player_faction, ["orks"])
        enemy_faction = random.choice(possible_enemies)
        
        # Get template
        template = self.mission_templates[mission_type]
        name = random.choice(template["names"])
        description = random.choice(template["descriptions"])
        
        # Create mission
        mission = Mission(name, description, mission_type, difficulty, 
                         player_faction, enemy_faction)
        
        # Add type-specific objectives and parameters
        self._configure_mission_by_type(mission)
        
        # Adjust for difficulty
        self._adjust_for_difficulty(mission)
        
        return mission
    
    def _configure_mission_by_type(self, mission: Mission):
        """Configure mission based on its type"""
        if mission.mission_type == MissionType.ASSAULT:
            mission.add_objective(MissionObjective(
                "Eliminate All Enemies", "Destroy all enemy units on the battlefield",
                "eliminate", target_value=1, is_primary=True
            ))
            mission.add_objective(MissionObjective(
                "No Casualties", "Complete mission without losing any units",
                "preserve", target_value=1, is_primary=False
            ))
        
        elif mission.mission_type == MissionType.DEFEND:
            mission.add_objective(MissionObjective(
                "Survive the Assault", "Survive for the specified number of turns",
                "survive", target_value=8, is_primary=True
            ))
            mission.add_objective(MissionObjective(
                "Inflict Heavy Losses", "Destroy at least 3 enemy units",
                "eliminate", target_value=3, is_primary=False
            ))
            mission.turn_limit = 8
        
        elif mission.mission_type == MissionType.ESCORT:
            mission.add_objective(MissionObjective(
                "Protect the VIP", "Ensure the VIP unit reaches the extraction zone",
                "escort", target_value=1, is_primary=True
            ))
            mission.add_objective(MissionObjective(
                "Minimal Escort Losses", "Lose no more than 1 escort unit",
                "preserve", target_value=1, is_primary=False
            ))
            mission.special_rules.append("VIP Unit: One unit is designated as VIP and must reach the far edge")
        
        elif mission.mission_type == MissionType.SABOTAGE:
            mission.add_objective(MissionObjective(
                "Destroy Targets", "Destroy all 3 strategic targets",
                "sabotage", target_value=3, is_primary=True
            ))
            mission.add_objective(MissionObjective(
                "Stealth Bonus", "Complete without raising alarm (no unit takes damage first 3 turns)",
                "stealth", target_value=1, is_primary=False
            ))
            mission.special_rules.append("Sabotage Targets: 3 positions on the map must be reached and 'destroyed'")
        
        elif mission.mission_type == MissionType.EXTRACTION:
            mission.add_objective(MissionObjective(
                "Extract All Units", "Get all units to the extraction zone",
                "extract", target_value=1, is_primary=True
            ))
            mission.turn_limit = 10
            mission.special_rules.append("Hot Zone: Enemies spawn each turn after turn 3")
        
        elif mission.mission_type == MissionType.SURVIVAL:
            mission.add_objective(MissionObjective(
                "Survive the Waves", "Survive for 12 turns against increasing enemies",
                "survive", target_value=12, is_primary=True
            ))
            mission.add_objective(MissionObjective(
                "High Score", "Destroy at least 15 enemy units",
                "eliminate", target_value=15, is_primary=False
            ))
            mission.turn_limit = 12
            mission.special_rules.append("Endless Waves: Enemy reinforcements arrive every 2 turns")
        
        elif mission.mission_type == MissionType.CAPTURE:
            mission.add_objective(MissionObjective(
                "Control Points", "Control at least 3 strategic points at the same time",
                "control", target_value=3, is_primary=True
            ))
            mission.add_objective(MissionObjective(
                "Deny the Enemy", "Prevent enemy from controlling any points for 3 consecutive turns",
                "deny", target_value=3, is_primary=False
            ))
            mission.special_rules.append("Control Points: 5 positions on the map provide victory points when controlled")
        
        elif mission.mission_type == MissionType.ASSASSINATION:
            mission.add_objective(MissionObjective(
                "Eliminate Target", "Kill the enemy commander unit",
                "assassinate", target_value=1, is_primary=True
            ))
            mission.add_objective(MissionObjective(
                "Quick Strike", "Complete objective within 6 turns",
                "speed", target_value=6, is_primary=False
            ))
            mission.special_rules.append("Priority Target: Enemy commander has enhanced stats and abilities")
    
    def _adjust_for_difficulty(self, mission: Mission):
        """Adjust mission parameters based on difficulty"""
        if mission.difficulty == "easy":
            # More turns, fewer enemies, easier objectives
            if mission.turn_limit > 0:
                mission.turn_limit += 2
            mission.victory_points_needed = max(1, mission.victory_points_needed - 1)
        
        elif mission.difficulty == "hard":
            # Fewer turns, more enemies, harder objectives
            if mission.turn_limit > 0:
                mission.turn_limit = max(3, mission.turn_limit - 2)
            mission.victory_points_needed += 1
            
            # Add additional challenge objective
            challenge_objectives = [
                MissionObjective("Perfect Execution", "Take no casualties", "preserve", 1, False),
                MissionObjective("Speed Run", "Complete in minimum turns", "speed", 1, False),
                MissionObjective("Overkill", "Destroy 50% more enemies than required", "overkill", 1, False)
            ]
            mission.add_objective(random.choice(challenge_objectives))
        
        elif mission.difficulty == "expert":
            # Maximum challenge
            if mission.turn_limit > 0:
                mission.turn_limit = max(2, mission.turn_limit - 3)
            mission.victory_points_needed += 2
            mission.special_rules.append("Expert Mode: All enemy units have +2 to all stats")
    
    def get_campaign_missions(self, player_faction: str, campaign_progress: int) -> List[Mission]:
        """Generate a set of campaign missions"""
        missions = []
        
        # Define campaign structure
        campaign_types = [
            [MissionType.ASSAULT, MissionType.CAPTURE],  # Early missions
            [MissionType.DEFEND, MissionType.SABOTAGE],  # Mid missions
            [MissionType.EXTRACTION, MissionType.SURVIVAL],  # Late missions
            [MissionType.ASSASSINATION]  # Final mission
        ]
        
        stage = min(campaign_progress // 3, len(campaign_types) - 1)
        available_types = campaign_types[stage]
        
        # Generate 3-5 missions for current stage
        num_missions = random.randint(3, 5)
        
        for i in range(num_missions):
            mission_type = random.choice(available_types)
            
            # Increase difficulty as campaign progresses
            if campaign_progress < 3:
                difficulty = "easy"
            elif campaign_progress < 8:
                difficulty = "normal"
            elif campaign_progress < 15:
                difficulty = "hard"
            else:
                difficulty = "expert"
            
            mission = self.generate_mission(player_faction, difficulty, mission_type)
            missions.append(mission)
        
        return missions
