"""
Game State Module
Contains game state enums
"""
from enum import Enum, auto

class GameState(Enum):
    """Enum for different game states"""
    MAIN_MENU = auto()
    DIFFICULTY_SELECT = auto()
    SAVE_LOAD = auto()
    MISSION_SELECT = auto()
    BATTLE = auto()
    CUSTOMIZATION = auto()
    UNIT_MANAGEMENT = auto()
    OPTIONS = auto() 