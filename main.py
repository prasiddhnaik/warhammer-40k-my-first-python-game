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
    
    # Set up clocks for managing different frame rates
    render_clock = pygame.time.Clock()
    update_clock = pygame.time.Clock()

    # Frame rate settings
    target_render_fps = 60  # Smooth graphics
    target_update_fps = 30  # Stable game logic

    try:
        # Initialize game manager
        game_manager = GameManager(screen)

        # Start background music
        game_manager.audio_system.play_music("main_theme", loop=True, fade_in=2.0)

        # Timing variables for separated update/render loops
        last_update_time = pygame.time.get_ticks()
        update_interval = 1000 / target_update_fps  # Milliseconds between updates

        # Performance monitoring
        frame_count = 0
        last_fps_time = pygame.time.get_ticks()
        render_fps = 0
        update_fps = 0

        # Main game loop with separated update/render
        running = True
        while running:
            current_time = pygame.time.get_ticks()

            # Process events (every frame for responsiveness)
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

            # Update game state at fixed interval (30 FPS)
            if current_time - last_update_time >= update_interval:
                game_manager.update()
                last_update_time = current_time
                update_fps += 1

            # Render every frame (60 FPS)
            screen.fill((0, 0, 0))  # Clear screen
            game_manager.render()
            pygame.display.flip()

            # Performance monitoring
            frame_count += 1
            if current_time - last_fps_time >= 1000:  # Every second
                render_fps = frame_count
                if current_time % 5000 < 16:  # Print every 5 seconds
                    print(f"Performance: Render {render_fps} FPS, Update {update_fps} FPS")
                frame_count = 0
                update_fps = 0
                last_fps_time = current_time

            # Cap render frame rate
            render_clock.tick(target_render_fps)
            
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Clean up pygame
        pygame.quit()
        
if __name__ == "__main__":
    main() 