# TCG Foundation - Trading Card Game in Godot 4.x

A comprehensive Trading Card Game foundation built in Godot 4.x, focusing on smooth card UX and polished interactions.

## Features

### Card UX
- **Fan Layout in Hand**: Cards arrange in a beautiful arc with smooth animations
- **Hover Effects**: Cards lift and scale when hovered for visual feedback
- **Drag and Drop**: Intuitive card dragging from hand to play area
- **Draw Animation**: Smooth card draw from deck to hand
- **Shuffle Animation**: Visual shake effect when deck is shuffled
- **Attack Animation**: "Bash" animation when cards attack targets
- **Drop Zones**: Visual feedback for valid/invalid card placement

### Game Systems
- **Turn Management**: Automated turn switching between player and opponent
- **Mana System**: Incremental mana growth each turn
- **Health Tracking**: Player and minion health with visual feedback
- **Deck Management**: Deck, hand, and discard pile systems
- **Combat System**: Minion vs minion and minion vs player combat
- **Card Types**: Support for minions and spells

## Project Structure

```
tcg_godot/
├── scenes/
│   ├── main/
│   │   └── main_game.tscn          # Main game scene
│   ├── card/
│   │   └── card.tscn               # Card visual template
│   ├── ui/
│   │   ├── pile_viewer.tscn        # Pile viewing modal
│   │   └── game_ui.tscn            # HUD overlay
│   └── components/
│       ├── hand.tscn               # Hand container
│       ├── play_area.tscn          # Play area
│       └── pile_visual.tscn        # Deck/discard visuals
├── scripts/
│   ├── autoload/
│   │   ├── game_manager.gd         # Game state manager
│   │   ├── card_database.gd        # Card repository
│   │   └── card_animator.gd        # Animation utilities
│   ├── card/
│   │   ├── card.gd                 # Card behavior
│   │   └── card_data.gd            # Card data resource
│   ├── game/
│   │   ├── player.gd               # Player logic
│   │   ├── pile.gd                 # Base pile class
│   │   ├── deck.gd                 # Deck logic
│   │   ├── discard_pile.gd         # Discard pile
│   │   ├── hand.gd                 # Hand with fan layout
│   │   └── play_area.gd            # Play area management
│   └── ui/
│       ├── game_ui.gd              # HUD controller
│       └── pile_viewer.gd          # Pile viewer
└── resources/
    └── cards/
        ├── goblin_scout.tres       # Sample card data
        ├── knight_defender.tres
        └── ... (8 sample cards total)
```

## Getting Started

### Requirements
- Godot 4.3 or later

### Opening the Project
1. Open Godot 4.x
2. Click "Import"
3. Navigate to this folder and select `project.godot`
4. Click "Import & Edit"

### Running the Game
1. Press F5 or click the Play button in Godot
2. The game will start automatically with randomized decks

## How to Play

### Controls
- **Mouse**: Hover over cards to see them lift
- **Drag & Drop**: Click and drag cards from your hand to the play area
- **End Turn Button**: Click to end your turn (bottom right)
- **T Key**: Test combat (first player minion attacks first opponent minion/player)

### Gameplay Flow
1. Each turn, you draw a card and gain +1 max mana
2. Your mana refills to maximum at turn start
3. Drag cards from hand to play area to play them (costs mana)
4. Minions can attack enemy minions or the enemy player
5. Game ends when a player reaches 0 health

## Sample Cards

The game includes 8 sample cards:
- **Goblin Scout** (1 mana, 1/1): Quick and nimble
- **Forest Bear** (2 mana, 3/2): Fierce woodland creature
- **Skeleton Warrior** (2 mana, 2/2): Undead soldier
- **Knight Defender** (3 mana, 2/4): Stalwart defender
- **Fire Elemental** (4 mana, 5/3): Burns with intense flames
- **Ancient Dragon** (7 mana, 7/7): Legendary beast
- **Fireball** (3 mana spell): Deal damage
- **Healing Touch** (2 mana spell): Restore health

## Technical Highlights

### Fan Layout Algorithm
Cards in hand are positioned using an arc calculation with:
- Angle-based rotation for visual depth
- Horizontal spacing with configurable overlap
- Parabolic curve for subtle arc effect
- Dynamic z-indexing for proper card stacking

### Animation System
All animations use Godot 4's new Tween system:
- Parallel tweens for smooth multi-property animations
- Easing functions (EASE_OUT, TRANS_CUBIC) for natural motion
- Chained tweens for sequential animation steps
- Callback system for timing damage/effects

### Drag and Drop
- Reparenting to drag layer for proper z-ordering
- Mouse offset tracking prevents snapping
- Signal-based validation through GameManager
- Smooth return-to-hand animation on invalid drops

## Extending the Game

### Adding New Cards
1. Create new `.tres` file in `resources/cards/`
2. Set script to `CardData` resource
3. Configure card properties in inspector
4. Card will auto-load into database

### Creating Card Effects
Cards currently use placeholder effects. To add real effects:
1. Extend `CardData` with effect data
2. Add effect resolution in `GameManager.play_card()`
3. Create visual effects in `CardAnimator`

### Adding AI
The opponent is set up as a non-human player. To add AI:
1. Create `ai_player.gd` extending `Player`
2. Implement decision logic in `_process()` when `is_active_player`
3. Use existing game actions (draw, play, attack)

## Architecture

### Signal Flow
```
Card → Hand → GameManager → PlayArea
     ↓
CardAnimator (animations)
     ↓
GameUI (updates)
```

### State Management
- **Game State**: Managed by `GameManager` singleton
- **Card State**: Enum tracking card location (deck/hand/play/discard)
- **Turn State**: `current_player` reference with turn-based signals

## License

This is a demonstration project for educational purposes.

## Credits

Built with Godot 4.3 and GDScript.
