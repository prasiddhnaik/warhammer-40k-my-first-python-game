#!/usr/bin/env python3
"""
Warhammer 40K: Heroes of the Imperium - Professional Game Launcher
A professional application-style launcher for the Warhammer 40K game
"""
import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import os
import sys
import pygame
import threading
import time

class WarhammerLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title("Warhammer 40K: Heroes of the Imperium")
        self.root.geometry("800x600")
        self.root.configure(bg="#1a1a1a")
        self.root.resizable(False, False)

        # Initialize pygame mixer for sound effects
        pygame.mixer.init()

        # Game state
        self.game_process = None
        self.is_game_running = False

        # Create the main interface
        self.create_main_interface()

        # Load custom font if available
        self.custom_font = ("Arial", 12)

        # Center the window
        self.center_window()

        # Set up window close handler
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def create_main_interface(self):
        """Create the main launcher interface"""
        # Main container
        main_frame = tk.Frame(self.root, bg="#1a1a1a", padx=30, pady=30)
        main_frame.pack(expand=True, fill=tk.BOTH)

        # Header with logo/game title
        header_frame = tk.Frame(main_frame, bg="#1a1a1a")
        header_frame.pack(pady=(0, 40))

        # Game title with imperial styling
        title_label = tk.Label(
            header_frame,
            text="WARHAMMER 40K",
            font=("Arial", 36, "bold"),
            fg="#FFD700",
            bg="#1a1a1a"
        )
        title_label.pack()

        subtitle_label = tk.Label(
            header_frame,
            text="Heroes of the Imperium",
            font=("Arial", 18),
            fg="#FFA500",
            bg="#1a1a1a"
        )
        subtitle_label.pack(pady=(5, 0))

        # Game description
        desc_text = (
            "Command your armies across the grim darkness of the far future!\n"
            "Lead Space Marines, Chaos, Orks, Necrons, Tyranids, Eldar, and Tau\n"
            "in epic tactical battles for supremacy."
        )
        desc_label = tk.Label(
            main_frame,
            text=desc_text,
            font=("Arial", 11),
            fg="#CCCCCC",
            bg="#1a1a1a",
            justify="center",
            wraplength=600
        )
        desc_label.pack(pady=(0, 40))

        # Game features
        features_frame = tk.Frame(main_frame, bg="#2a2a2a", padx=20, pady=15)
        features_frame.pack(pady=(0, 30))

        features_label = tk.Label(
            features_frame,
            text="✦ 7 Factions  ✦ 30+ Units  ✦ Tactical Combat  ✦ Multiplayer Ready",
            font=("Arial", 10),
            fg="#FFD700",
            bg="#2a2a2a"
        )
        features_label.pack()

        # Launch button with imperial styling
        button_frame = tk.Frame(main_frame, bg="#1a1a1a")
        button_frame.pack(pady=(20, 0))

        self.launch_btn = tk.Button(
            button_frame,
            text="LAUNCH GAME",
            command=self.launch_game,
            font=("Arial", 16, "bold"),
            fg="#FFFFFF",
            bg="#8B0000",
            activebackground="#A00000",
            activeforeground="#FFFFFF",
            relief="raised",
            bd=8,
            padx=40,
            pady=15,
            cursor="hand2",
            width=20
        )
        self.launch_btn.pack()

        # Status and progress
        status_frame = tk.Frame(main_frame, bg="#1a1a1a")
        status_frame.pack(pady=(20, 0))

        self.status_label = tk.Label(
            status_frame,
            text="Ready to launch...",
            font=("Arial", 10),
            fg="#AAAAAA",
            bg="#1a1a1a"
        )
        self.status_label.pack()

        # Progress bar (hidden initially)
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(
            status_frame,
            variable=self.progress_var,
            maximum=100,
            length=300,
            mode='determinate'
        )
        self.progress_bar.pack(pady=(10, 0))
        self.progress_bar.pack_forget()  # Hide initially

        # Bind hover effects
        self.launch_btn.bind("<Enter>", lambda e: self.on_hover(True))
        self.launch_btn.bind("<Leave>", lambda e: self.on_hover(False))

        # Version info
        version_label = tk.Label(
            main_frame,
            text="v1.0.0 - For the Emperor!",
            font=("Arial", 8),
            fg="#666666",
            bg="#1a1a1a"
        )
        version_label.pack(side=tk.BOTTOM, pady=(20, 0))

    def center_window(self):
        """Center the window on the screen"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')

    def on_hover(self, is_hover):
        """Handle button hover effects"""
        if is_hover:
            self.launch_btn.configure(bg="#A00000")
            self.play_hover_sound()
        else:
            self.launch_btn.configure(bg="#8B0000")

    def play_hover_sound(self):
        """Play a subtle hover sound"""
        try:
            # Create a simple beep sound
            sample_rate = 22050
            frequency = 800
            duration = 0.05
            frames = int(duration * sample_rate)

            # Generate a clean sine wave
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
            sound.set_volume(0.2)
            sound.play()

        except Exception as e:
            print(f"Could not play hover sound: {e}")

    def show_progress(self, show=True):
        """Show or hide the progress bar"""
        if show:
            self.progress_bar.pack(pady=(10, 0))
        else:
            self.progress_bar.pack_forget()
            self.progress_var.set(0)

    def launch_game(self):
        """Launch the main game with enhanced feedback"""
        if self.is_game_running:
            messagebox.showinfo("Game Running", "The game is already running!")
            return

        try:
            # Update UI
            self.launch_btn.config(state="disabled", text="LAUNCHING...")
            self.status_label.config(text="Initializing game...", fg="#FFD700")
            self.show_progress(True)

            # Play launch sound
            self.play_launch_sound()

            # Get the directory where this launcher is located
            game_dir = os.path.dirname(os.path.abspath(__file__))

            # Simulate loading progress
            for i in range(0, 101, 10):
                self.progress_var.set(i)
                self.root.update()
                time.sleep(0.1)

            # Launch the main game using the absolute script path and
            # detach stdout/stderr so the child process won't block the launcher.
            main_script = os.path.join(game_dir, "main.py")
            self.game_process = subprocess.Popen(
                [sys.executable, main_script],
                cwd=game_dir,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True
            )

            self.is_game_running = True

            # Update UI
            self.status_label.config(text="Game launched successfully!", fg="#00FF00")
            self.launch_btn.config(text="GAME RUNNING", bg="#006400")

            # Start monitoring the game process
            threading.Thread(target=self.monitor_game, daemon=True).start()

        except Exception as e:
            error_msg = f"Failed to launch game: {str(e)}"
            self.status_label.config(text=error_msg, fg="#FF0000")
            self.launch_btn.config(state="normal", text="LAUNCH GAME", bg="#8B0000")
            self.show_progress(False)
            messagebox.showerror("Launch Error", error_msg)

    def play_launch_sound(self):
        """Play a satisfying launch sound"""
        try:
            sample_rate = 22050
            duration = 0.3
            frames = int(duration * sample_rate)

            # Create a rising tone with multiple harmonics
            import math
            samples = []
            for i in range(frames):
                t = i / sample_rate
                progress = t / duration

                # Rising frequency with harmonics
                base_freq = 300 + (600 * progress)
                sample = 0

                # Add harmonics for richness
                for harmonic in [1, 2, 3]:
                    harmonic_freq = base_freq * harmonic
                    sample += 4000 * (1/harmonic) * math.sin(2 * math.pi * harmonic_freq * t)

                # Apply envelope
                envelope = (1 - progress) ** 0.5  # Slow fade out
                sample = sample * envelope

                samples.append(int(sample))

            import numpy as np
            arr = np.asarray(samples, dtype=np.int16)
            arr = np.clip(arr, -32768, 32767).astype(np.int16)

            stereo = np.column_stack((arr, arr))
            sound = pygame.sndarray.make_sound(stereo)
            sound.set_volume(0.4)
            sound.play()

        except Exception as e:
            print(f"Could not play launch sound: {e}")

    def monitor_game(self):
        """Monitor the game process and update UI accordingly"""
        if self.game_process:
            self.game_process.wait()

            # Update UI when game closes
            self.root.after(0, self.on_game_closed)

    def on_game_closed(self):
        """Handle game closure"""
        self.is_game_running = False
        self.game_process = None
        self.status_label.config(text="Game closed. Ready to launch again.", fg="#AAAAAA")
        self.launch_btn.config(state="normal", text="LAUNCH GAME", bg="#8B0000")
        self.show_progress(False)

    def on_close(self):
        """Handle window close"""
        if self.is_game_running:
            if messagebox.askyesno("Exit Launcher",
                                 "The game is still running. Do you want to close it and exit?"):
                if self.game_process:
                    self.game_process.terminate()
                self.root.destroy()
        else:
            self.root.destroy()

def main():
    # Create the main window
    root = tk.Tk()

    # Set application icon (you can add an icon file later)
    try:
        # root.iconbitmap('icon.ico')  # For Windows
        # root.iconphoto(True, tk.PhotoImage(file='icon.png'))  # For other platforms
        pass
    except:
        pass

    # Create and start the launcher
    launcher = WarhammerLauncher(root)

    # Start the GUI event loop
    root.mainloop()

if __name__ == "__main__":
    main()
