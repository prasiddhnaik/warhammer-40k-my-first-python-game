"""
Spatial Partitioning System
Optimizes collision detection and distance calculations by dividing space into regions
"""
from typing import List, Dict, Set, Tuple, Optional, Any
import math

class SpatialGrid:
    """
    Spatial partitioning using a grid system for efficient collision detection
    """
    __slots__ = (
        'width', 'height', 'cell_size', 'grid_cols', 'grid_rows', 'grid',
        'object_positions', 'object_sizes'
    )

    def __init__(self, width: int, height: int, cell_size: int = 64):
        self.width = width
        self.height = height
        self.cell_size = cell_size
        self.grid_cols = math.ceil(width / cell_size)
        self.grid_rows = math.ceil(height / cell_size)

        # Initialize grid as list of sets for fast lookup
        self.grid: List[Set[str]] = [set() for _ in range(self.grid_cols * self.grid_rows)]

        # Object registry to track which objects are in which cells
        self.object_positions: Dict[str, Tuple[int, int]] = {}
        self.object_sizes: Dict[str, Tuple[int, int]] = {}

    def _get_cell_index(self, x: int, y: int) -> int:
        """Convert grid coordinates to 1D index"""
        grid_x = max(0, min(self.grid_cols - 1, x // self.cell_size))
        grid_y = max(0, min(self.grid_rows - 1, y // self.cell_size))
        return grid_y * self.grid_cols + grid_x

    def _get_cell_indices_for_object(self, x: int, y: int, width: int, height: int) -> Set[int]:
        """Get all cell indices that an object occupies"""
        cells = set()

        # Get the range of cells this object spans
        start_x = max(0, x // self.cell_size)
        end_x = min(self.grid_cols - 1, (x + width - 1) // self.cell_size)
        start_y = max(0, y // self.cell_size)
        end_y = min(self.grid_rows - 1, (y + height - 1) // self.cell_size)

        # Add all cells in the range
        for cy in range(start_y, end_y + 1):
            for cx in range(start_x, end_x + 1):
                cells.add(cy * self.grid_cols + cx)

        return cells

    def add_object(self, obj_id: str, x: int, y: int, width: int = 1, height: int = 1):
        """Add an object to the spatial grid"""
        self.remove_object(obj_id)  # Remove from old position if exists

        self.object_positions[obj_id] = (x, y)
        self.object_sizes[obj_id] = (width, height)

        # Add to all cells this object occupies
        cell_indices = self._get_cell_indices_for_object(x, y, width, height)
        for cell_index in cell_indices:
            self.grid[cell_index].add(obj_id)

    def remove_object(self, obj_id: str):
        """Remove an object from the spatial grid"""
        if obj_id not in self.object_positions:
            return

        # Remove from all cells
        x, y = self.object_positions[obj_id]
        width, height = self.object_sizes[obj_id]

        cell_indices = self._get_cell_indices_for_object(x, y, width, height)
        for cell_index in cell_indices:
            self.grid[cell_index].discard(obj_id)

        # Clean up registry
        del self.object_positions[obj_id]
        del self.object_sizes[obj_id]

    def update_object(self, obj_id: str, x: int, y: int, width: int = 1, height: int = 1):
        """Update an object's position in the spatial grid"""
        if obj_id not in self.object_positions:
            self.add_object(obj_id, x, y, width, height)
            return

        old_x, old_y = self.object_positions[obj_id]
        old_width, old_height = self.object_sizes[obj_id]

        # If position/size hasn't changed significantly, no need to update
        if (old_x == x and old_y == y and
            old_width == width and old_height == height):
            return

        # Remove from old cells
        old_cells = self._get_cell_indices_for_object(old_x, old_y, old_width, old_height)
        for cell_index in old_cells:
            self.grid[cell_index].discard(obj_id)

        # Add to new cells
        new_cells = self._get_cell_indices_for_object(x, y, width, height)
        for cell_index in new_cells:
            self.grid[cell_index].add(obj_id)

        # Update registry
        self.object_positions[obj_id] = (x, y)
        self.object_sizes[obj_id] = (width, height)

    def get_nearby_objects(self, x: int, y: int, radius: int) -> Set[str]:
        """Get all objects within a certain radius of a point"""
        nearby = set()

        # Calculate the range of cells to check
        start_x = max(0, (x - radius) // self.cell_size)
        end_x = min(self.grid_cols - 1, (x + radius) // self.cell_size)
        start_y = max(0, (y - radius) // self.cell_size)
        end_y = min(self.grid_rows - 1, (y + radius) // self.cell_size)

        # Check all cells in range
        for cy in range(start_y, end_y + 1):
            for cx in range(start_x, end_x + 1):
                cell_index = cy * self.grid_cols + cx
                nearby.update(self.grid[cell_index])

        return nearby

    def get_objects_in_area(self, x: int, y: int, width: int, height: int) -> Set[str]:
        """Get all objects within a rectangular area"""
        objects_in_area = set()

        # Get all cells in the area
        cell_indices = self._get_cell_indices_for_object(x, y, width, height)

        # Collect all objects from those cells
        for cell_index in cell_indices:
            objects_in_area.update(self.grid[cell_index])

        return objects_in_area

    def get_nearest_objects(self, x: int, y: int, max_objects: int = 10) -> List[Tuple[str, float]]:
        """Get nearest objects to a point, sorted by distance"""
        candidates = []

        # Get objects from nearby cells
        nearby = self.get_nearby_objects(x, y, self.cell_size * 3)  # Check 3 cell radius

        # Calculate distances and sort
        for obj_id in nearby:
            if obj_id in self.object_positions:
                obj_x, obj_y = self.object_positions[obj_id]
                distance = math.sqrt((x - obj_x) ** 2 + (y - obj_y) ** 2)
                candidates.append((obj_id, distance))

        # Sort by distance and return top candidates
        candidates.sort(key=lambda x: x[1])
        return candidates[:max_objects]

    def clear(self):
        """Clear all objects from the spatial grid"""
        for cell in self.grid:
            cell.clear()
        self.object_positions.clear()
        self.object_sizes.clear()

    def get_stats(self) -> Dict[str, Any]:
        """Get spatial grid statistics"""
        total_objects = len(self.object_positions)
        occupied_cells = sum(1 for cell in self.grid if cell)

        # Calculate average objects per cell
        avg_objects_per_cell = total_objects / (self.grid_cols * self.grid_rows)

        return {
            'grid_size': f'{self.grid_cols}x{self.grid_rows}',
            'cell_size': self.cell_size,
            'total_objects': total_objects,
            'occupied_cells': occupied_cells,
            'avg_objects_per_cell': avg_objects_per_cell,
            'empty_cells': len(self.grid) - occupied_cells
        }

class OptimizedCollisionDetector:
    """
    Optimized collision detection using spatial partitioning
    """
    __slots__ = ('spatial_grid',)

    def __init__(self, spatial_grid: SpatialGrid):
        self.spatial_grid = spatial_grid

    def find_closest_unit(self, units: List[Dict], target_pos: Tuple[int, int]) -> Optional[Dict]:
        """Find the closest unit to a target position using spatial partitioning"""
        x, y = target_pos

        # Get nearby objects from spatial grid
        nearby_obj_ids = self.spatial_grid.get_nearby_objects(x, y, 200)  # 200 pixel radius

        # Find units that are in nearby objects
        nearby_units = []
        for unit in units:
            unit_id = unit.get("id", unit.get("instance_id", str(id(unit))))
            if unit_id in nearby_obj_ids:
                nearby_units.append(unit)

        if not nearby_units:
            # Fallback to original method if no nearby units found
            return min(units, key=lambda u: self._calculate_distance(target_pos, u["position"]))

        # Find closest among nearby units
        return min(nearby_units, key=lambda u: self._calculate_distance(target_pos, u["position"]))

    def find_units_in_range(self, units: List[Dict], center_pos: Tuple[int, int], radius: int) -> List[Dict]:
        """Find all units within a certain radius using spatial partitioning"""
        x, y = center_pos

        # Get nearby objects from spatial grid
        nearby_obj_ids = self.spatial_grid.get_nearby_objects(x, y, radius)

        # Filter units that are in range
        units_in_range = []
        for unit in units:
            unit_id = unit.get("id", unit.get("instance_id", str(id(unit))))
            if unit_id in nearby_obj_ids:
                distance = self._calculate_distance(center_pos, unit["position"])
                if distance <= radius:
                    units_in_range.append(unit)

        return units_in_range

    def _calculate_distance(self, pos1: Tuple[int, int], pos2: Tuple[int, int]) -> float:
        """Calculate Manhattan distance between two positions"""
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])

# Global instances
spatial_grid = SpatialGrid(1920, 1080, 64)  # Standard 1080p resolution
collision_detector = OptimizedCollisionDetector(spatial_grid)
