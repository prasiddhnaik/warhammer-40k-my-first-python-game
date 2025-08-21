# Warhammer 40k Game - Image Acquisition Guide

## 🎯 **Priority Missing Assets**

### **CRITICAL - Necrons (0/10 complete)**
```
Required Necron Units:
- necron_overlord.jpg - Necron Overlord (leader)
- necron_warrior.jpg - Necron Warrior (basic troops) 
- necron_immortal.jpg - Necron Immortal (elite troops)
- necron_destroyer.jpg - Necron Destroyer (fast attack)
- necron_lychguard.jpg - Necron Lychguard (bodyguard)
- necron_cryptek.jpg - Necron Cryptek (technician)
- necron_deathmark.jpg - Necron Deathmark (sniper)
- canoptek_scarab.jpg - Canoptek Scarab (swarm)
- canoptek_wraith.jpg - Canoptek Wraith (phase unit)
- necron_monolith.jpg - Necron Monolith (heavy vehicle)
```

### **HIGH PRIORITY - Complete Existing Factions**

#### **Space Marines (Missing 4/10)**
- space_marine_librarian.jpg - Psychic warrior
- space_marine_chaplain.jpg - Spiritual leader  
- space_marine_dreadnought.jpg - Walking tank
- space_marine_assault.jpg - Jump pack troops

#### **Chaos Marines (Missing 6/10)**
- chaos_sorcerer.jpg - Psychic chaos warrior
- plague_marine.jpg - Nurgle disease troops
- noise_marine.jpg - Slaanesh sonic warriors
- thousand_sons.jpg - Tzeentch magic marines
- daemon_prince.jpg - Ascended chaos lord
- chaos_cultist.jpg - Human followers

#### **Tau (Missing 7/10)**
- tau_commander.jpg - Battlesuit leader
- tau_pathfinder.jpg - Scout troops
- tau_stealth_suit.jpg - Infiltration unit
- tau_ethereal.jpg - Caste leader
- tau_broadside.jpg - Heavy weapons platform
- tau_kroot.jpg - Alien auxiliary
- tau_hammerhead.jpg - Main battle tank

#### **Eldar (Missing 6/10)**
- eldar_autarch.jpg - Military commander
- eldar_ranger.jpg - Sniper specialist
- eldar_warlock.jpg - Psychic support
- eldar_fire_dragon.jpg - Anti-armor specialist
- eldar_wave_serpent.jpg - Transport vehicle
- eldar_wraithlord.jpg - Construct warrior

#### **Orks (Missing 4/10)**
- ork_warboss.jpg - Faction leader
- ork_mekboy.jpg - Technician
- ork_weirdboy.jpg - Psychic ork
- ork_deffkopta.jpg - Flying unit

## 🔍 **Recommended Image Sources**

### **1. Lexicanum Warhammer 40k Wiki**
```
URL: https://wh40k.lexicanum.com/
- Comprehensive unit galleries
- High-quality official artwork
- Organized by faction and unit type
- Download images, resize to 128x128px
```

### **2. Warhammer 40k Fandom Wiki**
```
URL: https://warhammer40k.fandom.com/
- Extensive image galleries
- Multiple angles and variants
- Clear unit identification
- Good for reference material
```

### **3. Pinterest Collections**
```
Search Terms:
- "Warhammer 40k [faction] artwork"
- "40k unit sprites pixel art"
- "Warhammer miniature photography"
- Always verify usage rights
```

### **4. Steam Workshop Collections**
```
Games with Warhammer 40k mods:
- Total War: Warhammer mods
- Civilization VI 40k mods
- Age of Empires 40k mods
- Check mod descriptions for asset permissions
```

### **5. Official Games Workshop**
```
Warhammer Community:
- Daily artwork posts
- Faction focus articles
- Model galleries
- Always credit source
```

## 🛠️ **Image Processing Workflow**

### **Step 1: Download Source Images**
```bash
# Create temporary processing folder
mkdir ~/Downloads/wh40k_images
cd ~/Downloads/wh40k_images

# Organize by faction
mkdir necrons space_marines chaos_marines tau eldar orks ui backgrounds
```

### **Step 2: Resize and Process**
```bash
# Using ImageMagick (install with: brew install imagemagick)
# Resize to game requirements (128x128 for units)

# For unit sprites:
magick input_image.jpg -resize 128x128! output_unit.jpg

# For backgrounds:
magick input_background.jpg -resize 1280x720! output_background.jpg

# For UI elements (various sizes):
magick input_ui.jpg -resize 64x64! output_icon.jpg
```

### **Step 3: Copy to Game Directory**
```bash
# Navigate to your game directory
cd /Users/prasiddhnaik/Desktop/warhammer40k_game/game/assets/images/

# Copy processed images to appropriate folders
cp ~/Downloads/wh40k_images/necrons/* units/necrons/
cp ~/Downloads/wh40k_images/ui/* ui/
cp ~/Downloads/wh40k_images/backgrounds/* backgrounds/
```

## 🎨 **Creating Missing UI Elements**

### **Button Assets**
```
Required UI Elements:
- button_normal.png (120x40px)
- button_hover.png (120x40px) 
- button_pressed.png (120x40px)
- panel_background.png (variable)
- faction_icons/ (64x64px each)
```

### **Faction Icons Needed**
```
Create or find 64x64px icons for:
- space_marines_icon.png
- chaos_marines_icon.png
- eldar_icon.png
- orks_icon.png
- tau_icon.png
- necrons_icon.png
```

## 📋 **Quick Search Keywords**

### **For Each Faction**
```
Necrons:
- "Necron Warrior miniature"
- "Necron Overlord artwork" 
- "Canoptek Wraith model"
- "Necron Monolith 40k"

Space Marines:
- "Space Marine Dreadnought"
- "Librarian 40k artwork"
- "Chaplain skull helmet"
- "Assault Marine jump pack"

Chaos:
- "Plague Marine Nurgle"
- "Noise Marine Slaanesh"
- "Thousand Sons Tzeentch"
- "Chaos Sorcerer artwork"

Tau:
- "Tau Commander battlesuit"
- "Kroot Carnivore miniature"
- "Hammerhead tank Tau"
- "Stealth Suit 40k"

Eldar:
- "Eldar Autarch artwork"
- "Fire Dragon aspect warrior"
- "Wave Serpent transport"
- "Wraithlord construct"

Orks:
- "Ork Warboss miniature"
- "Mekboy technician"
- "Weirdboy psychic ork"
- "Deffkopta flying unit"
```

## ⚖️ **Legal Considerations**

### **Fair Use Guidelines**
- ✅ Educational/fan project use
- ✅ Non-commercial distribution
- ✅ Credited original sources
- ✅ Transformed/resized for game use

### **Attribution Requirements**
```
Create: /game/assets/ATTRIBUTION.md

Content should include:
- Original image source
- Original artist/creator
- License type (if known)
- Transformation details
```

### **Safe Practices**
- Always credit original artists
- Use official artwork when possible
- Avoid selling game with copyrighted assets
- Consider commissioning original art for commercial use

## 🚀 **Automated Collection Script**

I can create a Python script to help batch process images:

```python
# image_processor.py
import os
from PIL import Image

def process_unit_image(input_path, output_path, size=(128, 128)):
    """Process and resize unit images"""
    with Image.open(input_path) as img:
        # Resize maintaining aspect ratio
        img.thumbnail(size, Image.Resampling.LANCZOS)
        
        # Create square canvas with transparent background
        canvas = Image.new('RGBA', size, (0, 0, 0, 0))
        
        # Center the image on canvas
        x = (size[0] - img.width) // 2
        y = (size[1] - img.height) // 2
        canvas.paste(img, (x, y))
        
        # Save as PNG with transparency
        canvas.save(output_path, 'PNG')

# Usage example:
# process_unit_image('necron_warrior_source.jpg', 'units/necrons/necron_warrior.png')
```

## 📊 **Progress Tracking**

### **Current Completion Status**
- Space Marines: 60% (6/10)
- Chaos Marines: 40% (4/10) 
- Eldar: 40% (4/10)
- Orks: 60% (6/10)
- Tau: 30% (3/10)
- **Necrons: 0% (0/10) - PRIORITY**
- UI Elements: 0% (0/20)
- Backgrounds: 0% (0/10)

### **Target Completion**
- **Phase 1**: Complete Necrons faction (10 images)
- **Phase 2**: Fill gaps in existing factions (27 images)
- **Phase 3**: Add UI elements (20 images) 
- **Phase 4**: Add background images (10 images)

**Total Target: 67 additional images needed**

This guide will help you systematically expand your image collection to create a visually complete Warhammer 40k tactical experience!
