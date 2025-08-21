#!/usr/bin/env python3
"""
Warhammer 40K: Heroes of the Imperium
Main game entry point
"""
import os
import sys
import pygame
from game.core.game_manager import GameManager

def main():
    """Main function to initialize and run the game"""
    # Initialize pygame
    pygame.init()
    pygame.display.set_caption("Warhammer 40K: Heroes of the Imperium")
    
    # Create fullscreen display
    screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    
    # Set up clock for managing frame rate
    clock = pygame.time.Clock()
    fps = 60
    
    try:
        # Initialize game manager
        game_manager = GameManager(screen)
        
        # Start background music
        game_manager.audio_system.play_music("main_theme", loop=True, fade_in=2.0)
        
        # Main game loop
        running = True
        while running:
            # Process events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    # Global hotkeys
                    if event.key == pygame.K_F5:
                        # Quick save
                        game_manager.quick_save(1)
                    elif event.key == pygame.K_F9:
                        # Quick load
                        game_manager.quick_load(1)
                    elif event.key == pygame.K_F10:
                        # Manual save
                        game_manager.save_game()
                
                # Pass events to game manager
                game_manager.handle_event(event)
            
            # Update game state
            game_manager.update()
            
            # Render the game
            screen.fill((0, 0, 0))  # Clear screen
            game_manager.render()
            pygame.display.flip()
            
            # Cap the frame rate
            clock.tick(fps)
            
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Clean up pygame
        pygame.quit()
        
if __name__ == "__main__":
    main() 