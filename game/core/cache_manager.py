"""
Cache Manager Module
Provides intelligent caching for expensive calculations
"""
import time
from typing import Dict, List, Tuple, Any, Optional
from collections import defaultdict

class CacheManager:
    """
    Intelligent caching system for expensive calculations
    Automatically handles cache invalidation and size limits
    """
    __slots__ = (
        'max_cache_size', 'distance_cache', 'move_range_cache', 'attack_range_cache',
        'unit_power_cache', 'ai_decision_cache', 'cache_timestamps', 'access_counts',
        'invalidation_intervals'
    )

    def __init__(self, max_cache_size: int = 10000):
        self.max_cache_size = max_cache_size

        # Cache storage with timestamps
        self.distance_cache: Dict[Tuple[Tuple[int, int], Tuple[int, int]], float] = {}
        self.move_range_cache: Dict[Tuple[Tuple[int, int], int, int], List[Tuple[int, int]]] = {}
        self.attack_range_cache: Dict[Tuple[Tuple[int, int], int, int], List[Tuple[int, int]]] = {}
        self.unit_power_cache: Dict[str, float] = {}
        self.ai_decision_cache: Dict[str, Dict[str, Any]] = {}

        # Cache timestamps for invalidation
        self.cache_timestamps: Dict[str, float] = {}

        # Cache access counts for LRU eviction
        self.access_counts: Dict[str, int] = defaultdict(int)

        # Cache invalidation intervals (seconds)
        self.invalidation_intervals = {
            'distance': 300,      # 5 minutes
            'move_range': 30,     # 30 seconds
            'attack_range': 30,   # 30 seconds
            'unit_power': 60,     # 1 minute
            'ai_decision': 10,    # 10 seconds (AI decisions change frequently)
        }

    def get_distance(self, pos1: Tuple[int, int], pos2: Tuple[int, int]) -> Optional[float]:
        """Get cached distance calculation"""
        cache_key = (pos1, pos2)
        normalized_key = (min(pos1, pos2), max(pos1, pos2))  # Normalize order

        if normalized_key in self.distance_cache:
            self.access_counts[f'distance_{normalized_key}'] += 1
            return self.distance_cache[normalized_key]
        return None

    def set_distance(self, pos1: Tuple[int, int], pos2: Tuple[int, int], distance: float):
        """Cache distance calculation"""
        cache_key = (pos1, pos2)
        normalized_key = (min(pos1, pos2), max(pos1, pos2))

        if len(self.distance_cache) >= self.max_cache_size:
            self._evict_oldest('distance')

        self.distance_cache[normalized_key] = distance
        self.cache_timestamps[f'distance_{normalized_key}'] = time.time()
        self.access_counts[f'distance_{normalized_key}'] = 1

    def get_move_range(self, start_pos: Tuple[int, int], move_range: int, grid_width: int) -> Optional[List[Tuple[int, int]]]:
        """Get cached move range calculation"""
        cache_key = (start_pos, move_range, grid_width)
        cache_name = f'move_range_{cache_key}'

        if cache_key in self.move_range_cache:
            if not self._is_cache_expired(cache_name):
                self.access_counts[cache_name] += 1
                return self.move_range_cache[cache_key]
            else:
                # Remove expired cache
                del self.move_range_cache[cache_key]
                del self.cache_timestamps[cache_name]

        return None

    def set_move_range(self, start_pos: Tuple[int, int], move_range: int, grid_width: int, positions: List[Tuple[int, int]]):
        """Cache move range calculation"""
        cache_key = (start_pos, move_range, grid_width)
        cache_name = f'move_range_{cache_key}'

        if len(self.move_range_cache) >= self.max_cache_size:
            self._evict_oldest('move_range')

        self.move_range_cache[cache_key] = positions
        self.cache_timestamps[cache_name] = time.time()
        self.access_counts[cache_name] = 1

    def get_attack_range(self, start_pos: Tuple[int, int], attack_range: int, grid_width: int) -> Optional[List[Tuple[int, int]]]:
        """Get cached attack range calculation"""
        cache_key = (start_pos, attack_range, grid_width)
        cache_name = f'attack_range_{cache_key}'

        if cache_key in self.attack_range_cache:
            if not self._is_cache_expired(cache_name):
                self.access_counts[cache_name] += 1
                return self.attack_range_cache[cache_key]
            else:
                # Remove expired cache
                del self.attack_range_cache[cache_key]
                del self.cache_timestamps[cache_name]

        return None

    def set_attack_range(self, start_pos: Tuple[int, int], attack_range: int, grid_width: int, positions: List[Tuple[int, int]]):
        """Cache attack range calculation"""
        cache_key = (start_pos, attack_range, grid_width)
        cache_name = f'attack_range_{cache_key}'

        if len(self.attack_range_cache) >= self.max_cache_size:
            self._evict_oldest('attack_range')

        self.attack_range_cache[cache_key] = positions
        self.cache_timestamps[cache_name] = time.time()
        self.access_counts[cache_name] = 1

    def get_unit_power(self, unit_id: str) -> Optional[float]:
        """Get cached unit power calculation"""
        cache_name = f'unit_power_{unit_id}'

        if unit_id in self.unit_power_cache:
            if not self._is_cache_expired(cache_name):
                self.access_counts[cache_name] += 1
                return self.unit_power_cache[unit_id]
            else:
                # Remove expired cache
                del self.unit_power_cache[unit_id]
                del self.cache_timestamps[cache_name]

        return None

    def set_unit_power(self, unit_id: str, power: float):
        """Cache unit power calculation"""
        cache_name = f'unit_power_{unit_id}'

        if len(self.unit_power_cache) >= self.max_cache_size:
            self._evict_oldest('unit_power')

        self.unit_power_cache[unit_id] = power
        self.cache_timestamps[cache_name] = time.time()
        self.access_counts[cache_name] = 1

    def get_ai_decision(self, decision_key: str) -> Optional[Dict[str, Any]]:
        """Get cached AI decision"""
        cache_name = f'ai_decision_{decision_key}'

        if decision_key in self.ai_decision_cache:
            if not self._is_cache_expired(cache_name):
                self.access_counts[cache_name] += 1
                return self.ai_decision_cache[decision_key]
            else:
                # Remove expired cache
                del self.ai_decision_cache[decision_key]
                del self.cache_timestamps[cache_name]

        return None

    def set_ai_decision(self, decision_key: str, decision: Dict[str, Any]):
        """Cache AI decision"""
        cache_name = f'ai_decision_{decision_key}'

        if len(self.ai_decision_cache) >= self.max_cache_size:
            self._evict_oldest('ai_decision')

        self.ai_decision_cache[decision_key] = decision
        self.cache_timestamps[cache_name] = time.time()
        self.access_counts[cache_name] = 1

    def _is_cache_expired(self, cache_name: str) -> bool:
        """Check if cache entry has expired"""
        if cache_name not in self.cache_timestamps:
            return True

        cache_type = cache_name.split('_')[0]
        if cache_type not in self.invalidation_intervals:
            return False

        age = time.time() - self.cache_timestamps[cache_name]
        return age > self.invalidation_intervals[cache_type]

    def _evict_oldest(self, cache_type: str):
        """Evict oldest cache entries of a specific type using LRU"""
        # Find all cache entries of this type
        candidates = []
        for cache_name, timestamp in self.cache_timestamps.items():
            if cache_name.startswith(f'{cache_type}_'):
                access_count = self.access_counts.get(cache_name, 0)
                candidates.append((cache_name, timestamp, access_count))

        if not candidates:
            return

        # Sort by access count (ascending) then by age (oldest first)
        candidates.sort(key=lambda x: (x[2], x[1]))

        # Remove the oldest/least used entry
        oldest_name, _, _ = candidates[0]

        # Remove from appropriate cache
        if cache_type == 'distance':
            # Distance cache uses normalized keys, need to reconstruct
            pass  # Distance cache eviction is simpler
        elif cache_type == 'move_range':
            # Find and remove the key
            for key in list(self.move_range_cache.keys()):
                if f'move_range_{key}' == oldest_name:
                    del self.move_range_cache[key]
                    break
        elif cache_type == 'attack_range':
            for key in list(self.attack_range_cache.keys()):
                if f'attack_range_{key}' == oldest_name:
                    del self.attack_range_cache[key]
                    break
        elif cache_type == 'unit_power':
            for key in list(self.unit_power_cache.keys()):
                if f'unit_power_{key}' == oldest_name:
                    del self.unit_power_cache[key]
                    break
        elif cache_type == 'ai_decision':
            for key in list(self.ai_decision_cache.keys()):
                if f'ai_decision_{key}' == oldest_name:
                    del self.ai_decision_cache[key]
                    break

        # Clean up timestamps and access counts
        del self.cache_timestamps[oldest_name]
        del self.access_counts[oldest_name]

    def clear_cache(self, cache_type: str = None):
        """Clear specific cache type or all caches"""
        if cache_type is None or cache_type == 'all':
            self.distance_cache.clear()
            self.move_range_cache.clear()
            self.attack_range_cache.clear()
            self.unit_power_cache.clear()
            self.ai_decision_cache.clear()
            self.cache_timestamps.clear()
            self.access_counts.clear()
        elif cache_type == 'distance':
            self.distance_cache.clear()
        elif cache_type == 'move_range':
            self.move_range_cache.clear()
        elif cache_type == 'attack_range':
            self.attack_range_cache.clear()
        elif cache_type == 'unit_power':
            self.unit_power_cache.clear()
        elif cache_type == 'ai_decision':
            self.ai_decision_cache.clear()

        # Remove associated timestamps and access counts
        keys_to_remove = [k for k in self.cache_timestamps.keys()
                         if cache_type is None or k.startswith(f'{cache_type}_')]
        for key in keys_to_remove:
            del self.cache_timestamps[key]
            if key in self.access_counts:
                del self.access_counts[key]

    def get_cache_stats(self) -> Dict[str, int]:
        """Get cache statistics"""
        return {
            'distance_entries': len(self.distance_cache),
            'move_range_entries': len(self.move_range_cache),
            'attack_range_entries': len(self.attack_range_cache),
            'unit_power_entries': len(self.unit_power_cache),
            'ai_decision_entries': len(self.ai_decision_cache),
            'total_entries': (len(self.distance_cache) + len(self.move_range_cache) +
                            len(self.attack_range_cache) + len(self.unit_power_cache) +
                            len(self.ai_decision_cache))
        }

# Global cache manager instance
cache_manager = CacheManager()
