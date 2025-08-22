"""
Object Pool Manager
Reuses frequently created objects to reduce memory allocation overhead
"""
import pygame
from typing import Dict, List, Any, Optional, Tuple
from collections import defaultdict

class ObjectPool:
    """
    Generic object pool for reusing frequently created objects
    """
    __slots__ = ('max_pool_size', 'pools', 'pool_sizes', 'hit_counts', 'miss_counts')

    def __init__(self, max_pool_size: int = 100):
        self.max_pool_size = max_pool_size
        self.pools: Dict[str, List[Any]] = defaultdict(list)
        self.pool_sizes: Dict[str, int] = defaultdict(int)
        self.hit_counts: Dict[str, int] = defaultdict(int)
        self.miss_counts: Dict[str, int] = defaultdict(int)

    def get_rect(self, x: int = 0, y: int = 0, width: int = 0, height: int = 0) -> pygame.Rect:
        """Get a reusable Rect object"""
        pool_key = 'rect'

        # Try to get from pool
        if self.pools[pool_key]:
            rect = self.pools[pool_key].pop()
            self.hit_counts[pool_key] += 1

            # Reset the rect properties
            rect.x = x
            rect.y = y
            rect.width = width
            rect.height = height
            return rect

        # Create new rect if pool is empty
        self.miss_counts[pool_key] += 1
        return pygame.Rect(x, y, width, height)

    def return_rect(self, rect: pygame.Rect):
        """Return a Rect object to the pool"""
        pool_key = 'rect'

        if self.pool_sizes[pool_key] < self.max_pool_size:
            # Reset the rect
            rect.x = 0
            rect.y = 0
            rect.width = 0
            rect.height = 0

            self.pools[pool_key].append(rect)
            self.pool_sizes[pool_key] += 1

    def get_surface(self, size: Tuple[int, int], flags: int = 0) -> pygame.Surface:
        """Get a reusable Surface object"""
        pool_key = f'surface_{size}_{flags}'

        # Try to get from pool
        if self.pools[pool_key]:
            surface = self.pools[pool_key].pop()
            self.hit_counts[pool_key] += 1
            return surface

        # Create new surface if pool is empty
        self.miss_counts[pool_key] += 1
        return pygame.Surface(size, flags)

    def return_surface(self, surface: pygame.Surface):
        """Return a Surface object to the pool"""
        size = surface.get_size()
        flags = surface.get_flags()
        pool_key = f'surface_{size}_{flags}'

        if self.pool_sizes[pool_key] < self.max_pool_size:
            # Clear the surface
            surface.fill((0, 0, 0, 0))

            self.pools[pool_key].append(surface)
            self.pool_sizes[pool_key] += 1

    def get_font(self, name: str = None, size: int = 24) -> pygame.font.Font:
        """Get a reusable Font object"""
        pool_key = f'font_{name}_{size}'

        # Try to get from pool
        if self.pools[pool_key]:
            font = self.pools[pool_key].pop()
            self.hit_counts[pool_key] += 1
            return font

        # Create new font if pool is empty
        self.miss_counts[pool_key] += 1
        if name:
            return pygame.font.SysFont(name, size)
        else:
            return pygame.font.SysFont(None, size)

    def return_font(self, font: pygame.font.Font):
        """Return a Font object to the pool"""
        # We can't easily determine the original name and size, so we skip pooling fonts
        # as they are relatively expensive to create but not frequently created
        pass

    def get_list(self, initial_size: int = 0) -> list:
        """Get a reusable list object"""
        pool_key = 'list'

        # Try to get from pool
        if self.pools[pool_key]:
            lst = self.pools[pool_key].pop()
            self.hit_counts[pool_key] += 1

            # Clear and resize the list
            lst.clear()
            if initial_size > 0:
                lst.extend([None] * initial_size)
            return lst

        # Create new list if pool is empty
        self.miss_counts[pool_key] += 1
        return [None] * initial_size if initial_size > 0 else []

    def return_list(self, lst: list):
        """Return a list object to the pool"""
        pool_key = 'list'

        if self.pool_sizes[pool_key] < self.max_pool_size:
            # Clear the list
            lst.clear()

            self.pools[pool_key].append(lst)
            self.pool_sizes[pool_key] += 1

    def clear_pool(self, pool_type: str = None):
        """Clear specific pool or all pools"""
        if pool_type is None:
            self.pools.clear()
            self.pool_sizes.clear()
        else:
            if pool_type in self.pools:
                del self.pools[pool_type]
                del self.pool_sizes[pool_type]

    def get_pool_stats(self) -> Dict[str, Dict[str, int]]:
        """Get pool statistics"""
        stats = {}
        for pool_key in self.pools.keys():
            stats[pool_key] = {
                'size': self.pool_sizes[pool_key],
                'hits': self.hit_counts[pool_key],
                'misses': self.miss_counts[pool_key],
                'hit_rate': (self.hit_counts[pool_key] /
                           (self.hit_counts[pool_key] + self.miss_counts[pool_key])
                           if (self.hit_counts[pool_key] + self.miss_counts[pool_key]) > 0 else 0)
            }
        return stats

# Global object pool instance
object_pool = ObjectPool()
