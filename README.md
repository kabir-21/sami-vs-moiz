# Sami v/s Moiz

A simple 1v1 fighting game built with Pygame where you slap your opponent!

## Installation

1. Install Pygame:
```bash
pip install pygame
```

## Running the Game

```bash
python slap_fight.py
```

## Controls

### Home Screen
- **1 Key**: Select Sami
- **2 Key**: Select Moiz
- **Enter**: Start game after selecting a fighter

### In-Game
- **Left Arrow**: Move left
- **Right Arrow**: Move right
- **Up Arrow**: Jump
- **Space Bar**: Throw slap attack

### Game Over
- **R Key**: Return to home screen and restart

## How to Play

1. Select your fighter on the home screen (SAMI or MOIZ)
2. The other fighter becomes the AI opponent
3. Move around and throw slaps at your opponent
4. **Important:** You can only have one slap in the air at a time! Wait for it to hit or disappear before throwing another
5. Each slap that hits deals 20 damage
6. First fighter to reach 0 health loses!

## Assets

The game includes visual and sound assets in the `assets/` directory:

### Visual Assets
- `assets/sami_player.png` - Full player sprite for SAMI used in-game (displayed at 100x150 pixels)
- `assets/moiz_player.png` - Full player sprite for MOIZ used in-game (displayed at 100x150 pixels)
- `assets/fighter1_face.png` - Face portrait for SAMI on selection screen (recommended: 100x100 pixels)
- `assets/fighter2_face.png` - Face portrait for MOIZ on selection screen (recommended: 100x100 pixels)
- `assets/hand_slap.png` - Slap projectile sprite (60x60 pixels, no rotation, transparent background)
- `assets/wall.jpg` - Game background image (scaled to 800x600 pixels)

### Sound Assets
- `assets/sound/slap.mp3` - Slap impact sound effect
- `assets/sound/sami.mp3` - MOIZ's voice when hit
- `assets/sound/moiz.mp3` - SAMIS's voice when hit

If visual assets don't exist, the game will automatically use colored shapes as placeholders. The game will work without sounds if audio files are missing.

## Game Features

- ✅ Single-player vs AI
- ✅ Fighter selection screen (Choose SAMI or MOIZ)
- ✅ **Custom background** - Wall.png displays as game environment
- ✅ Physics-based movement with gravity and jumping
- ✅ Projectile-based combat system
- ✅ **One slap at a time** - Can only throw another slap after current one hits or vanishes
- ✅ **Directional slap sprites** - Hand slaps flip to face the direction they're traveling
- ✅ **Sound effects** - Slap impact sounds and fighter-specific hit sounds
- ✅ **Collision prevention** - Players cannot cross positions (they push apart to maintain order)
- ✅ Health bars with visual feedback
- ✅ Hit detection and damage system
- ✅ Simple AI opponent with random behavior
- ✅ Win/lose conditions
- ✅ 60 FPS smooth gameplay

## AI Behavior

The AI opponent has simple but challenging behavior:
- Randomly moves left and right every 60 frames
- Randomly jumps every 120 frames
- Attacks every 180 frames OR when player is within 200 pixels

## Technical Details

- Screen Resolution: 800x600 pixels
- Frame Rate: 60 FPS
- Health: 100 HP per fighter
- Slap Damage: 20 HP
- Slap Speed: 10 pixels/frame
- Movement Speed: 5 pixels/frame
- Jump Velocity: -15 pixels/frame
- Gravity: 0.5 pixels/frame²

## Code Structure

The game is organized into modular classes:
- `Fighter`: Handles fighter physics, movement, and rendering
- `Slap`: Manages slap projectiles with rotation animation
- `Game`: Main game loop and state management (Home, Playing, Game Over)

Enjoy the game! 👋💥

