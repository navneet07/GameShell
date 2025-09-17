# Play Matrix 🎮

A powerful command-line interface for launching and managing terminal-based games.

## Features

- 🎯 **Game Registry**: Automatically detects and manages games in your Games directory
- 🚀 **Easy Launch**: Launch games directly or through an interactive menu
- 🔧 **Smart Detection**: Checks game requirements and build status
- 📦 **Extensible**: Easy to add new games to the registry
- 🎨 **Beautiful UI**: Colorful terminal interface with clear status indicators
- ✨ **ASCII Art Logos**: Powered by oh-my-logo for stunning visual banners
- 🌈 **13 Color Palettes**: Choose from gradient themes for logos and game banners

## Installation

### Quick Install (Recommended)
```bash
# From the CLI directory
pip install -e .

# Now you can use 'play-matrix' from anywhere!
play-matrix
```

### Manual Usage
```bash
# Make executable
chmod +x play_matrix.py

# Run directly
./play_matrix.py
```

## Usage

### Interactive Mode (Default)
```bash
play-matrix
```
This launches the beautiful interactive menu where you can browse and select games.

### List Games
```bash
play-matrix --list
# or
play-matrix -l
```

### Launch Game Directly
```bash
play-matrix tetris
```

### Logo Generation (New!)
```bash
# Generate custom ASCII art logos
play-matrix logo "MY TEXT" fire

# List all available color palettes
play-matrix logo-palettes

# Examples with different palettes
play-matrix logo "HELLO WORLD" matrix
play-matrix logo "AWESOME" sunset
play-matrix logo "RETRO" ocean
```

### Help
```bash
play-matrix --help
```

## Currently Supported Games

- **Tetris**: Classic Tetris game built with Haskell/Brick
  - Auto-detects if Haskell Stack is installed
  - Offers to build the game if needed
  - Full game status checking

## Adding New Games

Games are automatically detected, but you can also manually add them by editing `Games/games.json`:

```json
{
  "mygame": {
    "name": "My Awesome Game",
    "description": "A cool terminal game",
    "path": "/path/to/game",
    "executable": "python game.py",
    "type": "python",
    "working_dir": "/path/to/game",
    "requirements": ["python3"],
    "build_command": "make build",
    "category": "action"
  }
}
```

### Game Configuration Fields

- `name`: Display name of the game
- `description`: Brief description
- `path`: Path to game directory
- `executable`: Command to run the game
- `type`: Game type (haskell, python, binary, etc.)
- `working_dir`: Directory to run the game from
- `requirements`: List of required commands/tools
- `build_command`: Command to build the game (optional)
- `category`: Game category (puzzle, action, strategy, etc.)

## Development

### Project Structure
```
CLI/
├── play_matrix.py      # Main CLI application
├── setup.py           # Installation script
├── Games/             # Games directory
│   ├── games.json     # Game registry (auto-generated)
│   └── tetris-main/   # Example game
└── README.md          # This file
```

### Requirements

- Python 3.6+
- Games may have their own requirements (automatically checked)

## License

MIT License - Feel free to modify and distribute!

## Contributing

1. Add your game to the `Games/` directory
2. The registry will auto-detect it on next run
3. Or manually add it to `games.json` for custom configuration

---

**Happy Gaming!** 🎮✨
