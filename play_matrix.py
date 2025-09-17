#!/usr/bin/env python3
"""
Play Matrix - Terminal Games CLI
A command-line interface for launching and managing terminal games.
"""

import os
import sys
import json
import subprocess
import argparse
from pathlib import Path
from typing import Dict, List, Optional
import platform

class Color:
    """ANSI color codes for terminal output"""
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    END = '\033[0m'

class GameRegistry:
    """Manages the registry of available games"""
    
    def __init__(self, games_dir: Path):
        self.games_dir = games_dir
        self.config_file = games_dir / "games.json"
        self.games = self._load_games()
    
    def _load_games(self) -> Dict:
        """Load games configuration from JSON file"""
        if self.config_file.exists():
            with open(self.config_file, 'r') as f:
                return json.load(f)
        else:
            # Create default config with detected games
            default_config = self._detect_games()
            self._save_games(default_config)
            return default_config
    
    def _save_games(self, games: Dict):
        """Save games configuration to JSON file"""
        with open(self.config_file, 'w') as f:
            json.dump(games, f, indent=2)
    
    def _detect_games(self) -> Dict:
        """Automatically detect games in the games directory"""
        games = {}
        
        # Detect Tetris
        tetris_dir = self.games_dir / "tetris-main"
        if tetris_dir.exists():
            games["tetris"] = {
                "name": "Tetris",
                "description": "Classic Tetris game in terminal",
                "path": str(tetris_dir),
                "executable": "stack exec tetris",
                "type": "haskell",
                "working_dir": str(tetris_dir),
                "requirements": ["stack", "ghc"],
                "build_command": "stack build",
                "category": "puzzle"
            }
        
        return games
    
    def list_games(self) -> List[str]:
        """Return list of available game IDs"""
        return list(self.games.keys())
    
    def get_game(self, game_id: str) -> Optional[Dict]:
        """Get game configuration by ID"""
        return self.games.get(game_id)
    
    def add_game(self, game_id: str, config: Dict):
        """Add a new game to the registry"""
        self.games[game_id] = config
        self._save_games(self.games)

class PlayMatrix:
    """Main Play Matrix CLI class"""
    
    def __init__(self):
        self.script_dir = Path(__file__).parent
        self.games_dir = self.script_dir / "Games"
        self.registry = GameRegistry(self.games_dir)
        self.oh_my_logo_path = self.script_dir / "oh-my-logo-main"
    
    def print_banner(self, text: str = "GAMESHELL", palette: str = 'matrix'):
        """Print the Play Matrix banner with dynamic ASCII art using oh-my-logo"""
        try:
            # Use oh-my-logo without --filled for single-line ASCII art
            result = subprocess.run([
                'node', 
                str(self.oh_my_logo_path / 'dist' / 'index.js'),
                text,
                palette,
                '-d', 'horizontal'  # Horizontal gradient for better single-line effect
            ], capture_output=True, text=True, check=True)
            
            # Print the generated logo
            print()
            print(result.stdout)
            
            # Add subtitle
            subtitle = f"{Color.CYAN}Terminal Games Launcher{Color.END}"
            print(f"{' ' * 15}{subtitle}")
            print()
            
        except (subprocess.CalledProcessError, FileNotFoundError):
            # Fallback to simple banner if oh-my-logo fails
            self._print_fallback_banner(text)
    
    def _print_fallback_banner(self, text: str):
        """Print a simple fallback banner if oh-my-logo is not available"""
        banner_text = text.upper()
        border = "=" * (len(banner_text) + 4)
        
        print()
        print(f"{Color.CYAN}{Color.BOLD}")
        print(f"╔{border}╗")
        print(f"║  {banner_text}  ║")
        print(f"╚{border}╝")
        print(f"{Color.END}")
        print(f"{Color.CYAN}Terminal Games Launcher{Color.END}")
        print()
    
    def list_games(self):
        """List all available games"""
        games = self.registry.games
        if not games:
            print(f"{Color.YELLOW}No games found in the registry.{Color.END}")
            return
        
        print(f"{Color.BOLD}Available Games:{Color.END}\n")
        for i, (game_id, config) in enumerate(games.items(), 1):
            status = self._check_game_status(config)
            status_color = Color.GREEN if status == "✓" else Color.RED
            
            print(f"{Color.BOLD}{i:2d}.{Color.END} {Color.CYAN}{config['name']}{Color.END}")
            print(f"     {config['description']}")
            print(f"     Category: {config.get('category', 'Unknown')}")
            print(f"     Status: {status_color}{status}{Color.END}")
            if status != "✓":
                self._print_requirements(config)
            print()
    
    def _check_game_status(self, config: Dict) -> str:
        """Check if a game is ready to play"""
        # Check if working directory exists
        working_dir = config.get('working_dir', '')
        if not Path(working_dir).exists():
            return "✗ Directory not found"
        
        # Check requirements with special handling for Haskell/Stack projects
        requirements = config.get('requirements', [])
        for req in requirements:
            if req == 'ghc' and config.get('type') == 'haskell':
                # For Haskell projects, check if Stack can provide GHC
                if self._command_exists('stack') and self._stack_has_ghc(working_dir):
                    continue  # GHC available via Stack
                elif not self._command_exists(req):
                    return f"✗ Missing {req}"
            elif not self._command_exists(req):
                return f"✗ Missing {req}"
        
        # For Haskell games, check if built
        if config.get('type') == 'haskell':
            if working_dir and not self._is_haskell_built(working_dir):
                return "⚠ Needs build"
        
        return "✓"
    
    def _command_exists(self, command: str) -> bool:
        """Check if a command exists in PATH"""
        try:
            subprocess.run(['which', command], capture_output=True, check=True)
            return True
        except subprocess.CalledProcessError:
            return False
    
    def _stack_has_ghc(self, working_dir: str) -> bool:
        """Check if Stack can provide GHC for this project"""
        try:
            result = subprocess.run(
                ['stack', 'exec', '--', 'which', 'ghc'], 
                cwd=working_dir,
                capture_output=True, 
                check=True
            )
            return len(result.stdout.strip()) > 0
        except subprocess.CalledProcessError:
            return False
    
    def _is_haskell_built(self, working_dir: str) -> bool:
        """Check if Haskell project is built"""
        # Simple check - look for .stack-work directory
        return Path(working_dir, '.stack-work').exists()
    
    def _print_requirements(self, config: Dict):
        """Print requirements for a game"""
        requirements = config.get('requirements', [])
        if requirements:
            print(f"     Requirements: {', '.join(requirements)}")
        
        build_cmd = config.get('build_command')
        if build_cmd:
            print(f"     Build with: {Color.YELLOW}{build_cmd}{Color.END}")
    
    def launch_game(self, game_id: str):
        """Launch a specific game"""
        game = self.registry.get_game(game_id)
        if not game:
            print(f"{Color.RED}Game '{game_id}' not found.{Color.END}")
            return False
        
        # Check game status
        status = self._check_game_status(game)
        if status != "✓":
            print(f"{Color.RED}Cannot launch {game['name']}: {status}{Color.END}")
            
            # Offer to build if needed
            if "Needs build" in status and game.get('build_command'):
                response = input(f"Would you like to build {game['name']} now? (y/N): ")
                if response.lower() == 'y':
                    return self._build_game(game)
            return False
        
        # Show game-specific banner
        self._show_game_banner(game)
        
        print(f"{Color.GREEN}Launching {game['name']}...{Color.END}")
        
        # Change to working directory and execute
        working_dir = game.get('working_dir', self.games_dir)
        executable = game['executable']
        
        try:
            os.chdir(working_dir)
            subprocess.run(executable, shell=True)
            return True
        except KeyboardInterrupt:
            print(f"\n{Color.YELLOW}Game interrupted by user.{Color.END}")
            return True
        except Exception as e:
            print(f"{Color.RED}Error launching game: {e}{Color.END}")
            return False
    
    def _show_game_banner(self, game: Dict):
        """Show a beautiful banner for the game being launched"""
        game_name = game['name'].upper()
        category = game.get('category', 'game')
        
        # Choose palette based on game category
        palette_map = {
            'puzzle': 'purple',
            'action': 'fire',
            'strategy': 'ocean',
            'arcade': 'matrix',
            'adventure': 'forest',
            'simulation': 'dawn'
        }
        palette = palette_map.get(category.lower(), 'sunset')
        
        # Generate game logo using oh-my-logo
        try:
            result = subprocess.run([
                'node', 
                str(self.oh_my_logo_path / 'dist' / 'index.js'),
                game_name,
                palette,
                '--filled'
            ], capture_output=True, text=True, check=True)
            
            print("\n" + "="*60)
            print(result.stdout)
            print(f"{' ' * 20}{Color.YELLOW}{game.get('description', '')}{Color.END}")
            print("="*60 + "\n")
            
        except (subprocess.CalledProcessError, FileNotFoundError):
            # Simple fallback banner
            print(f"\n{Color.BOLD}{Color.CYAN}🎮 {game_name} 🎮{Color.END}")
            print(f"{Color.YELLOW}{game.get('description', '')}{Color.END}\n")
    
    def generate_logo(self, text: str, palette: str = 'grad-blue', filled: bool = False):
        """Generate a custom ASCII art logo using oh-my-logo"""
        try:
            cmd = [
                'node', 
                str(self.oh_my_logo_path / 'dist' / 'index.js'),
                text,
                palette
            ]
            if filled:
                cmd.append('--filled')
                
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            print(result.stdout)
            
        except (subprocess.CalledProcessError, FileNotFoundError) as e:
            print(f"{Color.RED}Error generating logo: {e}{Color.END}")
            print(f"{Color.YELLOW}Fallback: {text}{Color.END}")
    
    def list_logo_palettes(self):
        """List available logo color palettes using oh-my-logo"""
        try:
            result = subprocess.run([
                'node', 
                str(self.oh_my_logo_path / 'dist' / 'index.js'),
                '',
                '--list-palettes'
            ], capture_output=True, text=True, check=True)
            
            print(f"{Color.BOLD}Available Logo Palettes:{Color.END}\n")
            print(result.stdout)
            
        except (subprocess.CalledProcessError, FileNotFoundError):
            print(f"{Color.YELLOW}oh-my-logo not available. Using basic palettes:{Color.END}")
            palettes = ['grad-blue', 'sunset', 'dawn', 'nebula', 'ocean', 'fire', 'forest', 'gold', 'purple', 'mint', 'coral', 'matrix', 'mono']
            for palette in palettes:
                print(f"  {palette}")
            print()
    
    def _build_game(self, game: Dict) -> bool:
        """Build a game using its build command"""
        build_cmd = game.get('build_command')
        working_dir = game.get('working_dir')
        
        if not build_cmd or not working_dir:
            print(f"{Color.RED}No build command available for {game['name']}.{Color.END}")
            return False
        
        print(f"{Color.YELLOW}Building {game['name']}...{Color.END}")
        
        try:
            os.chdir(working_dir)
            result = subprocess.run(build_cmd, shell=True)
            if result.returncode == 0:
                print(f"{Color.GREEN}Build successful!{Color.END}")
                return True
            else:
                print(f"{Color.RED}Build failed.{Color.END}")
                return False
        except Exception as e:
            print(f"{Color.RED}Build error: {e}{Color.END}")
            return False
    
    def interactive_menu(self):
        """Show interactive game selection menu"""
        games = self.registry.games
        if not games:
            print(f"{Color.YELLOW}No games available.{Color.END}")
            return
        
        while True:
            self.print_banner()
            self.list_games()
            
            try:
                choice = input(f"{Color.BOLD}Select a game (1-{len(games)}) or 'q' to quit: {Color.END}")
                
                if choice.lower() == 'q':
                    print(f"{Color.CYAN}Thanks for using Play Matrix!{Color.END}")
                    break
                
                try:
                    game_num = int(choice)
                    if 1 <= game_num <= len(games):
                        game_id = list(games.keys())[game_num - 1]
                        self.launch_game(game_id)
                        input(f"\n{Color.YELLOW}Press Enter to return to menu...{Color.END}")
                    else:
                        print(f"{Color.RED}Invalid selection.{Color.END}")
                        input(f"{Color.YELLOW}Press Enter to continue...{Color.END}")
                except ValueError:
                    print(f"{Color.RED}Invalid input. Please enter a number.{Color.END}")
                    input(f"{Color.YELLOW}Press Enter to continue...{Color.END}")
            
            except KeyboardInterrupt:
                print(f"\n{Color.CYAN}Thanks for using Play Matrix!{Color.END}")
                break

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Play Matrix - Terminal Games Launcher",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  play-matrix                           # Interactive menu
  play-matrix list                     # List all games
  play-matrix tetris                   # Launch Tetris directly
  play-matrix logo "MY TEXT"           # Generate custom ASCII art
  play-matrix logo "HELLO" fire        # Generate with fire palette
  play-matrix logo-palettes            # List available color palettes
  play-matrix --help                   # Show this help
        """
    )
    
    # Main arguments
    parser.add_argument('action', nargs='?', help='Action: game name, "logo", or "logo-palettes"')
    parser.add_argument('text_or_palette', nargs='?', help='For logo: text to render. For games: ignored')
    parser.add_argument('palette', nargs='?', default='grad-blue', help='Color palette for logo generation')
    parser.add_argument('-f', '--font', default='standard', help='Font name (if figlet available)')
    parser.add_argument('--list', '-l', action='store_true', help='List available games')
    parser.add_argument('--version', '-v', action='version', version='Play Matrix 1.0.0')
    
    args = parser.parse_args()
    
    pm = PlayMatrix()
    
    # Handle different actions
    if args.list:
        pm.print_banner()
        pm.list_games()
    elif args.action == 'logo':
        if not args.text_or_palette:
            print("Error: Logo command requires text to render")
            sys.exit(1)
        pm.generate_logo(args.text_or_palette, args.palette, args.font)
    elif args.action == 'logo-palettes':
        pm.list_logo_palettes()
    elif args.action:
        # Try to launch as a game
        pm.launch_game(args.action)
    else:
        pm.interactive_menu()

if __name__ == '__main__':
    main()
