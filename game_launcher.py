#!/usr/bin/env python3
"""
Warhammer 40K: Heroes of the Imperium - Game Launcher
A clickable launcher for the Warhammer 40K game
"""
import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import os
import sys
import pygame

class GameLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title("Warhammer 40K: Heroes of the Imperium - Launcher")
        self.root.geometry("600x400")
        self.root.configure(bg="#2b2b2b")

        # Initialize pygame mixer for sound effects
        pygame.mixer.init()

        # Create main frame
        main_frame = tk.Frame(root, bg="#2b2b2b", padx=20, pady=20)
        main_frame.pack(expand=True, fill=tk.BOTH)

        # Title
        title_label = tk.Label(
            main_frame,
            text="WARHAMMER 40K:\nHeroes of the Imperium",
            font=("Arial", 24, "bold"),
            fg="#FFD700",
            bg="#2b2b2b",
            justify="center"
        )
        title_label.pack(pady=(0, 30))

        # Game info
        info_text = (
            "Command your armies across the grim darkness of the far future!\n"
            "Lead Space Marines, Orks, Tau, Eldar, Necrons, and Tyranids\n"
            "in epic tactical battles for supremacy."
        )
        info_label = tk.Label(
            main_frame,
            text=info_text,
            font=("Arial", 12),
            fg="#FFFFFF",
            bg="#2b2b2b",
            justify="center",
            wraplength=500
        )
        info_label.pack(pady=(0, 40))

        # Launch button
        launch_btn = tk.Button(
            main_frame,
            text="LAUNCH GAME",
            command=self.launch_game,
            font=("Arial", 16, "bold"),
            fg="#FFFFFF",
            bg="#8B0000",
            activebackground="#A00000",
            activeforeground="#FFFFFF",
            relief="raised",
            bd=5,
            padx=30,
            pady=15,
            cursor="hand2"
        )
        launch_btn.pack()

        # Status label
        self.status_label = tk.Label(
            main_frame,
            text="Ready to launch...",
            font=("Arial", 10),
            fg="#AAAAAA",
            bg="#2b2b2b"
        )
        self.status_label.pack(pady=(20, 0))

        # Bind hover effects
        launch_btn.bind("<Enter>", lambda e: self.on_hover(launch_btn, True))
        launch_btn.bind("<Leave>", lambda e: self.on_hover(launch_btn, False))

        # Center the window
        self.center_window()

    def center_window(self):
        """Center the window on the screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')

    def on_hover(self, button, is_hover):
        """Handle button hover effects"""
        if is_hover:
            button.configure(bg="#A00000")
            self.play_hover_sound()
        else:
            button.configure(bg="#8B0000")

    def play_hover_sound(self):
        """Play a subtle hover sound"""
        try:
            # Create a simple beep sound
            sample_rate = 22050
            frequency = 800
            duration = 0.05
            frames = int(duration * sample_rate)

            # Generate a simple sine wave
            import math
            samples = []
            for i in range(frames):
                t = i / sample_rate
                sample = 8000 * math.sin(2 * math.pi * frequency * t) * (1 - t/duration)
                samples.append(int(sample))

            # Create sound
            import numpy as np
            arr = np.asarray(samples, dtype=np.int16)
            arr = np.clip(arr, -32768, 32767).astype(np.int16)

            # Create stereo sound
            stereo = np.column_stack((arr, arr))
            sound = pygame.sndarray.make_sound(stereo)
            sound.set_volume(0.3)
            sound.play()

        except Exception as e:
            print(f"Could not play hover sound: {e}")

    def launch_game(self):
        """Launch the main game"""
        try:
            self.status_label.config(text="Launching game...", fg="#FFD700")
            self.root.update()

            # Play launch sound
            self.play_launch_sound()

            # Get the directory where this launcher is located
            game_dir = os.path.dirname(os.path.abspath(__file__))

            # Launch the main game
            subprocess.Popen([sys.executable, "main.py"], cwd=game_dir)

            self.status_label.config(text="Game launched successfully!", fg="#00FF00")

            # Close launcher after a short delay
            self.root.after(1000, self.root.destroy)

        except Exception as e:
            error_msg = f"Failed to launch game: {str(e)}"
            self.status_label.config(text=error_msg, fg="#FF0000")
            messagebox.showerror("Launch Error", error_msg)

    def play_launch_sound(self):
        """Play a satisfying launch sound"""
        try:
            sample_rate = 22050
            duration = 0.2
            frames = int(duration * sample_rate)

            # Create a rising tone
            import math
            samples = []
            for i in range(frames):
                t = i / sample_rate
                frequency = 400 + (800 * (t / duration))  # Rising frequency
                sample = 12000 * math.sin(2 * math.pi * frequency * t) * (1 - t/duration)
                samples.append(int(sample))

            import numpy as np
            arr = np.asarray(samples, dtype=np.int16)
            arr = np.clip(arr, -32768, 32767).astype(np.int16)

            stereo = np.column_stack((arr, arr))
            sound = pygame.sndarray.make_sound(stereo)
            sound.set_volume(0.5)
            sound.play()

        except Exception as e:
            print(f"Could not play launch sound: {e}")

def main():
    # Create the main window
    root = tk.Tk()

    # Set window icon if available
    try:
        # You could add an icon file here later
        pass
    except:
        pass

    # Create and start the launcher
    launcher = GameLauncher(root)

    # Start the GUI event loop
    root.mainloop()

if __name__ == "__main__":
    main()
