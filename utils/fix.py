print("Fixing indentation...")
with open("game/ui/battle_scene.py", "r") as f: lines = f.readlines()
lines[1359] = "                        self.last_action = \"Victory achieved with Frag Rocket\"
"
lines[1364] = "                        self.last_action = \"Defeat - friendly fire from Frag Rocket\"
"
with open("game/ui/battle_scene.py", "w") as f: f.writelines(lines)
