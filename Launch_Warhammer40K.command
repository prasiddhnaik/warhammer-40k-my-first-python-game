#!/bin/bash
# Warhammer 40K Game Launcher
# Double-click this file to launch the game!

echo "Launching Warhammer 40K: Heroes of the Imperium..."
echo "For the Emperor!"

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Change to the game directory
cd "$SCRIPT_DIR"

# Launch the Python launcher
python3 warhammer_launcher.py

echo "Game launcher closed."
read -p "Press Enter to continue..."
