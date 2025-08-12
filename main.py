#!/usr/bin/env python3
"""
Chess 3D OpenGL - Main Entry Point - FIXED VERSION
A complete 3D chess game built with Python, PyGame, and OpenGL
CORREGIDO: Event handling y game loop funcionando

Usage:
    python main.py [options]

Options:
    --help, -h          Show this help message
    --debug             Enable debug mode
    --grid              Show grid helper
    --light-helpers     Show light helpers
    --physics-debug     Enable physics debugging
    --fullscreen        Start in fullscreen mode
    --width WIDTH       Window width (default: 1200)
    --height HEIGHT     Window height (default: 800)
    --fps FPS           Max FPS (default: 60)
    --ai-level LEVEL    AI difficulty level 1-5 (default: 3)

Controls:
    Left Click          Select/move pieces
    Right Click + Drag  Rotate camera
    Mouse Wheel         Zoom in/out
    R                   Restart game
    ESC                 Exit game
    F11                 Toggle fullscreen

Created by: Xavier Navia
Enhanced with: Trimesh for 3D model loading
"""

import sys
import os
import argparse
import traceback
from typing import Optional

# Add src to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

# Import required dependencies
try:
    import pygame
    from OpenGL.GL import *
    import numpy as np
    import trimesh  
    print("✅ All required packages loaded successfully")
except ImportError as e:
    print(f"❌ Missing required dependency: {e}")
    print("\n📦 To install missing dependencies:")
    print("pip install pygame PyOpenGL PyOpenGL_accelerate numpy python-chess trimesh networkx shapely")
    sys.exit(1)

# Import our game modules - FIXED IMPORTS
try:
    from src.game.game import Game, GameOptions
    from src.global_types import WindowConfig, RenderConfig, GameConfig
    from src.utils.opengl_helpers import setup_opengl_state, check_gl_error
except ImportError as e:
    print(f"❌ Failed to import game modules: {e}")
    print("Make sure you're running from the project root directory")
    print("Error details:", str(e))
    sys.exit(1)


def print_system_info() -> None:
    """Print system and OpenGL information"""
    print("\n" + "="*50)
    print("           SYSTEM INFORMATION")
    print("="*50)
    
    try:
        print(f"🐍 Python: {sys.version.split()[0]}")
        print(f"🎮 Pygame: {pygame.version.ver}")
        print(f"🔺 Trimesh: {trimesh.__version__}")
        
        # OpenGL info (after context creation)
        vendor = glGetString(GL_VENDOR).decode() if glGetString(GL_VENDOR) else "Unknown"
        renderer = glGetString(GL_RENDERER).decode() if glGetString(GL_RENDERER) else "Unknown"
        version = glGetString(GL_VERSION).decode() if glGetString(GL_VERSION) else "Unknown"
        
        print(f"🖥️  OpenGL Vendor: {vendor}")
        print(f"🎨 OpenGL Renderer: {renderer}")
        print(f"📝 OpenGL Version: {version}")
        
    except Exception as e:
        print(f"⚠️  Could not get system info: {e}")
    
    print("="*50 + "\n")


def main() -> int:
    """
    Main entry point - FIXED EVENT HANDLING
    """
    print("♟️  Chess 3D OpenGL")
    print("🚀 Powered by Trimesh")
    print()
    
    try:
        # Parse arguments
        parser = argparse.ArgumentParser(
            description="Chess 3D OpenGL - A 3D chess game with Trimesh",
            formatter_class=argparse.RawDescriptionHelpFormatter)
        
        # Essential arguments only
        parser.add_argument('--debug', action='store_true', help='Enable debug mode')
        parser.add_argument('--grid', action='store_true', help='Show grid helper')
        parser.add_argument('--light-helpers', action='store_true', help='Show light helpers')
        parser.add_argument('--physics-debug', action='store_true', help='Enable physics debugging')
        parser.add_argument('--fullscreen', action='store_true', help='Start in fullscreen mode')
        parser.add_argument('--width', type=int, default=1200, help='Window width')
        parser.add_argument('--height', type=int, default=800, help='Window height')
        parser.add_argument('--fps', type=int, default=60, help='Maximum FPS')
        parser.add_argument('--ai-level', type=int, default=3, choices=range(1, 6), help='AI difficulty level 1-5')
        
        args = parser.parse_args()
        
        # Debug info
        if args.debug:
            print("🔧 Debug mode enabled")
            print(f"📐 Window: {args.width}x{args.height}")
            print(f"🎯 Max FPS: {args.fps}")
            print(f"🤖 AI Level: {args.ai_level}")
        
        # Create game options
        game_options = GameOptions(
            add_grid_helper=args.grid,
            light_helpers=args.light_helpers,
            cannon_debugger=args.physics_debug,
            window_width=args.width,
            window_height=args.height,
            fps=args.fps,
            fullscreen=args.fullscreen
        )
        
        # Initialize game
        print("🚀 Initializing Chess 3D OpenGL...")
        print("🔺 Using Trimesh for 3D model loading")
        
        game = Game(game_options)
        game.init()
        
        # Setup OpenGL state
        setup_opengl_state()
        
        # Print system info in debug mode
        if args.debug:
            print_system_info()
        
        # Check for OpenGL errors
        if check_gl_error("Initial setup"):
            print("⚠️  OpenGL errors detected during setup")
            return 1
        
        print("✅ Initialization complete!")
        print("🎮 Starting main game loop...")
        print("🔺 Trimesh models loaded and ready")
        print("Press F1 for controls help")
        
        # 🔥 FIXED GAME LOOP - Now properly handles all events
        running = True
        
        while running:
            # ✅ CRITICAL FIX: Let game handle ALL events
            # This enables mouse controls, UI, and everything else
            try:
                game.update()
                
                # Check if game wants to quit
                if not game.running:
                    running = False
                    
            except Exception as e:
                print(f"❌ Error in game loop: {e}")
                if args.debug:
                    traceback.print_exc()
                running = False
        
        print("👋 Shutting down...")
        game.cleanup()
        return 0
        
    except KeyboardInterrupt:
        print("\n⏹️  Game interrupted by user")
        return 0
        
    except Exception as e:
        print(f"💥 Fatal error: {e}")
        if '--debug' in sys.argv:
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)