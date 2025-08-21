"""
Base Scene Module
Provides a template for all game scenes
"""
import pygame

class Scene:
    """
    Base scene class for all game scenes
    """
    def __init__(self, game_manager):
        """Initialize the scene"""
        self.game_manager = game_manager
        self.resource_manager = game_manager.resource_manager
    
    def enter(self):
        """Called when entering this scene"""
        pass
    
    def exit(self):
        """Called when exiting this scene"""
        pass
    
    def handle_event(self, event):
        """Handle pygame events"""
        pass
    
    def update(self):
        """Update scene logic"""
        pass
    
    def render(self, screen):
        """Render the scene"""
        pass
    
    def draw_text(self, screen, text, position, font_name="medium", color=(255, 255, 255), 
                 centered=False, max_width=None, line_spacing=4):
        """Helper method to draw text on the screen with optional wrapping"""
        font = self.resource_manager.get_font(font_name)
        if not max_width:
            text_surface = font.render(text, True, color)
            if centered:
                text_rect = text_surface.get_rect(center=position)
            else:
                text_rect = text_surface.get_rect(topleft=position)
            screen.blit(text_surface, text_rect)
            return text_rect
        
        # Word wrap to fit max_width
        words = text.split(" ")
        lines = []
        current = ""
        for w in words:
            test = (current + (" " if current else "") + w).strip()
            if font.render(test, True, color).get_width() <= max_width:
                current = test
            else:
                if current:
                    lines.append(current)
                    current = w
                else:
                    # Single very long word, hard cut
                    lines.append(w)
                    current = ""
        if current:
            lines.append(current)
        
        # Draw lines
        x, y = position if not centered else (position[0], position[1])
        drawn_rect = None
        total_height = sum(font.render(ln, True, color).get_height() for ln in lines) + line_spacing * (len(lines) - 1)
        offset_y = -total_height // 2 if centered else 0
        for ln in lines:
            surf = font.render(ln, True, color)
            rect = surf.get_rect()
            if centered:
                rect.centerx = x
                rect.y = position[1] + offset_y
            else:
                rect.topleft = (x, y)
            screen.blit(surf, rect)
            drawn_rect = rect if drawn_rect is None else drawn_rect.union(rect)
            if centered:
                offset_y += surf.get_height() + line_spacing
            else:
                y += surf.get_height() + line_spacing
        return drawn_rect
    
    def draw_button(self, screen, text, position, size, font_name="medium", 
                   color=(200, 200, 200), hover_color=(255, 255, 255), 
                   bg_color=(50, 50, 50), hover_bg_color=(70, 70, 70),
                   centered=True, hover=False, border_radius=5):
        """Helper method to draw a button"""
        # Create button rectangle
        if centered:
            rect = pygame.Rect(0, 0, size[0], size[1])
            rect.center = position
        else:
            rect = pygame.Rect(position[0], position[1], size[0], size[1])
        
        # Draw button background
        bg = hover_bg_color if hover else bg_color
        pygame.draw.rect(screen, bg, rect, border_radius=border_radius)
        
        # Draw button text (auto-fit; wrap to max two lines if needed)
        text_color = hover_color if hover else color
        base_sizes = {"small": 24, "medium": 36, "large": 48, "title": 72}
        max_w = max(10, rect.width - 16)
        max_h = max(12, rect.height - 10)
        size_px = min(base_sizes.get(font_name, 36), max_h)
        min_px = 12
        
        def render_lines(fsize: int):
            fnt = pygame.font.Font(None, fsize)
            # First try single line
            surf = fnt.render(text, True, text_color)
            if surf.get_width() <= max_w and surf.get_height() <= max_h:
                return [surf]
            # Try two-line wrap at nearest space
            parts = text.split(" ")
            if len(parts) > 1:
                # Greedy wrap
                lines = []
                current = ""
                for w in parts:
                    test = (current + (" " if current else "") + w).strip()
                    if fnt.render(test, True, text_color).get_width() <= max_w:
                        current = test
                    else:
                        if current:
                            lines.append(current)
                            current = w
                        else:
                            lines.append(w)
                            current = ""
                if current:
                    lines.append(current)
                if len(lines) <= 2:
                    surfs = [fnt.render(ln, True, text_color) for ln in lines]
                    total_h = sum(s.get_height() for s in surfs) + 4
                    if total_h <= max_h and max(s.get_width() for s in surfs) <= max_w:
                        return surfs
            return None
        
        lines = None
        while size_px >= min_px and lines is None:
            lines = render_lines(size_px)
            if lines is None:
                size_px -= 2
        
        if lines is None:
            # As last resort, render ellipsized
            fnt = pygame.font.Font(None, min_px)
            txt = text
            while fnt.render(txt + "…", True, text_color).get_width() > max_w and len(txt) > 1:
                txt = txt[:-1]
            surf = fnt.render(txt + "…", True, text_color)
            lines = [surf]
        
        # Blit lines centered within rect
        total_h = sum(s.get_height() for s in lines) + (len(lines) - 1) * 4
        y = rect.centery - total_h // 2
        for s in lines:
            r = s.get_rect()
            r.centerx = rect.centerx
            r.y = y
            screen.blit(s, r)
            y += s.get_height() + 4
        
        return rect
    
    def is_point_inside_rect(self, point, rect):
        """Check if a point is inside a rectangle"""
        return rect.collidepoint(point) 