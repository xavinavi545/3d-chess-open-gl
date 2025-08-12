"""
Main Game class for Chess 3D OpenGL - FIXED VERSION
Equivalent to Game.ts with pygame/OpenGL instead of Three.js
CORREGIDO: Sistema de UI, Fix de interacción, Event handling
"""

import pygame
import sys
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
from typing import Optional, Callable
from dataclasses import dataclass
import chess

from ..logic.loading_manager.loading_manager import CustomLoadingManager
from ..scenes.chess_scene.chess_scene import ChessScene
from ..scenes.basic_scene.basic_scene import BasicScene, BasicSceneProps, BasicSceneOptions
from ..ui.menu_system import MenuSystem, MenuState


# Types integrados (anteriormente en types.py)
@dataclass
class GameOptions:
    """
    Game configuration options
    Equivalent to GameOptions interface in TypeScript
    """
    add_grid_helper: Optional[bool] = None
    light_helpers: Optional[bool] = None
    cannon_debugger: Optional[bool] = None
    
    # Additional Python-specific options
    window_width: Optional[int] = None
    window_height: Optional[int] = None
    fps: Optional[int] = None
    fullscreen: Optional[bool] = None
    vsync: Optional[bool] = None


class Game:
    """
    Main game class that manages the entire chess application
    Handles initialization, rendering, events and game state
    FIXED: Event handling and UI system
    """
    
    def __init__(self, options: Optional[GameOptions] = None):
        """Initialize the game with optional configuration"""
        self.options = options or GameOptions()
        
        # Window dimensions
        self.width = self.options.window_width or 1200
        self.height = self.options.window_height or 800
        
        # Core components
        self.loading_manager: Optional[CustomLoadingManager] = None
        self.active_scene: Optional[BasicScene] = None
        
        # UI System
        self.menu_system: Optional[MenuSystem] = None
        
        # Game state
        self.running = True
        self.clock = pygame.time.Clock()
        self.fps = self.options.fps or 60
        
        # Event handling
        self.resize_callback: Optional[Callable] = None
        
        # UI state
        self.show_start_button = True
        self.game_started = False
        
        # Initialize subsystems
        self._setup_loader()
        self._setup_renderer()
        self._setup_ui()
        self._add_resize_listener()
        
        # Create initial scene
        self.active_scene = self._create_chess_scene()
    
    def _setup_loader(self) -> None:
        """Initialize the loading manager"""
        self.loading_manager = CustomLoadingManager()
    
    def _setup_renderer(self) -> None:
        """Initialize pygame and OpenGL"""
        pygame.init()
        
        # Set up display
        flags = DOUBLEBUF | OPENGL
        if self.options.fullscreen:
            flags |= FULLSCREEN
            
        pygame.display.set_mode((self.width, self.height), flags)
        pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLEBUFFERS, 1)
        pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLESAMPLES, 8)
        glEnable(GL_MULTISAMPLE)
        glEnable(GL_NORMALIZE)
        glShadeModel(GL_SMOOTH)
        pygame.display.set_caption("Chess 3D - OpenGL")
        
        # OpenGL configuration
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glEnable(GL_COLOR_MATERIAL)
        
        # Lighting setup
        glLightfv(GL_LIGHT0, GL_POSITION, [5.0, 10.0, 5.0, 1.0])
        glLightfv(GL_LIGHT0, GL_AMBIENT, [0.3, 0.3, 0.3, 1.0])
        glLightfv(GL_LIGHT0, GL_DIFFUSE, [0.8, 0.8, 0.8, 1.0])
        glLightfv(GL_LIGHT0, GL_SPECULAR, [1.0, 1.0, 1.0, 1.0])
        
        # Material properties
        glMaterialfv(GL_FRONT_AND_BACK, GL_AMBIENT, [0.2, 0.2, 0.2, 1.0])
        glMaterialfv(GL_FRONT_AND_BACK, GL_DIFFUSE, [0.8, 0.8, 0.8, 1.0])
        glMaterialfv(GL_FRONT_AND_BACK, GL_SPECULAR, [0.3, 0.3, 0.3, 1.0])
        glMaterialf(GL_FRONT_AND_BACK, GL_SHININESS, 50.0)
        
        # Shadow mapping
        glEnable(GL_POLYGON_OFFSET_FILL)
        glPolygonOffset(1.0, 1.0)
        
        # Background color
        glClearColor(0.1, 0.1, 0.2, 1.0)
        
        # Set up projection matrix
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(45.0, self.width / self.height, 0.1, 100.0)
        glMatrixMode(GL_MODELVIEW)
    
    def _setup_ui(self) -> None:
        """Initialize UI system"""
        self.menu_system = MenuSystem(self.width, self.height)
        print("🎮 UI System initialized")
    
    def _add_resize_listener(self) -> None:
        """Set up window resize handling"""
        self.resize_callback = self._handle_resize
    
    def _handle_resize(self, new_width: int, new_height: int) -> None:
        """Handle window resize event"""
        self.width = new_width
        self.height = new_height
        
        # Update UI system dimensions
        if self.menu_system:
            self.menu_system.width = new_width
            self.menu_system.height = new_height
        
        # Update viewport
        glViewport(0, 0, new_width, new_height)
        
        # Update projection matrix
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(45.0, new_width / new_height, 0.1, 100.0)
        glMatrixMode(GL_MODELVIEW)
        
        # Update scene camera if available
        if self.active_scene and hasattr(self.active_scene, 'camera'):
            self.active_scene.camera.setup_projection(new_width, new_height)
    
    def _create_chess_scene(self) -> 'ChessScene':
        """Create a chess scene"""
        # Create the options object
        scene_options = BasicSceneOptions(
            add_grid_helper=self.options.add_grid_helper or False,
            light_helpers=self.options.light_helpers or False,
            cannon_debugger=self.options.cannon_debugger or False
        )
        
        # Create the props object
        scene_props = BasicSceneProps(
            loading_manager=self.loading_manager,
            options=scene_options
        )
        
        return ChessScene(scene_props)
    
    def _create_end_popup(self, end_msg: str) -> None:
        """Create end game popup"""
        print("\n" + "="*50)
        print("           GAME OVER")
        print("="*50)
        print(f"  {end_msg}")
        print("="*50)
        print("  Press 'R' to restart game")
        print("  Press 'ESC' to exit")
        print("="*50 + "\n")
        
        # Show game over in UI
        if self.menu_system:
            self.menu_system.show_game_over(end_msg)
        
        self.game_started = False
        self.show_start_button = True
    
    def _start_chess_game(self) -> None:
        """🔥 Start chess game - FIX CRÍTICO APLICADO"""
        print("🚀 Iniciando partida de ajedrez...")
        
        # Limpiar escena actual si existe
        if self.active_scene:
            self.active_scene.cleanup()
        
        # Crear nueva ChessScene
        self.active_scene = self._create_chess_scene()
        self.active_scene.init()
        
        # 🔥 FIX CRÍTICO - ¡ESTO HABILITA LA INTERACCIÓN!
        self.active_scene.start(self._on_end_game)
        
        # Actualizar estado del juego
        self.game_started = True
        self.show_start_button = False
        
        # ✅ FIXED: Ocultar menú
        if self.menu_system:
            self.menu_system.visible = False
        
        print("✅ ¡Partida iniciada! Puedes interactuar con las piezas.")
        print("🖱️  Haz click en una pieza blanca para empezar")
    
    def _restart_game(self) -> None:
        """Restart the game"""
        print("🔄 Reiniciando partida...")
        
        if self.active_scene:
            self.active_scene.cleanup()
        
        self.active_scene = self._create_chess_scene()
        self.active_scene.init()
        
        # 🔥 APLICAR EL MISMO FIX
        self.active_scene.start(self._on_end_game)
        
        self.game_started = True
        self.show_start_button = False
        
        # ✅ FIXED: Ocultar menú
        if self.menu_system:
            self.menu_system.visible = False
        
        print("✅ Partida reiniciada!")
    
    def _quit_game(self) -> None:
        """Quit game"""
        print("👋 Cerrando juego...")
        self.running = False
    
    def _on_end_game(self, chess_board: chess.Board, player_color: chess.Color) -> None:
        """Handle end game event"""
        end_msg = self._get_end_game_message(chess_board, player_color)
        self._create_end_popup(end_msg)
    
    def _get_end_game_message(self, chess_board: chess.Board, player_color: chess.Color) -> str:
        """Generate end game message"""
        is_player_turn = chess_board.turn == player_color
        
        if chess_board.is_checkmate():
            return "You lost the game by checkmate" if is_player_turn else "You won the game by checkmate"
        
        if chess_board.is_stalemate():
            return "The game ended with draw by stalemate"
        
        if chess_board.can_claim_threefold_repetition():
            return "The game ended with threefold repetition"
        
        if chess_board.is_seventyfive_moves():
            return "The game ended by 75-move rule"
        
        if chess_board.is_insufficient_material():
            return "The game ended with insufficient material"
        
        if chess_board.is_fivefold_repetition():
            return "The game ended with fivefold repetition"
        
        return "The game ended with draw"
    
    def _init_game(self) -> None:
        """Initialize the game"""
        if not self.active_scene:
            raise RuntimeError("There is no active scene at the moment")
        
        self.active_scene.init()
        self._show_main_menu()
    
    def _show_main_menu(self) -> None:
        """Show main menu using UI system"""
        if self.menu_system:
            self.menu_system.state = MenuState.MAIN_MENU
            self.menu_system.visible = True  # ✅ FIXED: usar visible = True
        
        print("\n" + "="*60)
        print("         🏁 CHESS 3D - OPENGL")
        print("="*60)
        print("  1. 🎮 Nueva Partida")
        print("  2. ⚙️ Configuración") 
        print("  3. ❓ Ayuda")
        print("  ESC. ❌ Salir")
        print("="*60)
        print("\n🎮 Presiona el número de la opción deseada")
        print("   O usa ESPACIO/ENTER para Nueva Partida")
        print("="*60 + "\n")
    
    def _update_game(self) -> None:
        """Update game state"""
        if not self.active_scene:
            raise RuntimeError("There is no active scene at the moment")
        
        # Update scene
        self.active_scene.update()
    
    def _handle_events(self) -> None:
        """🔥 FIXED EVENT HANDLING - Now properly handles all events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return
            
            elif event.type == pygame.VIDEORESIZE:
                self._handle_resize(event.w, event.h)
                continue
            
            # ✅ CRITICAL FIX: Let UI system handle events first, but only when visible
            ui_handled = False
            if self.menu_system and self.menu_system.visible:
                ui_handled = self.menu_system.handle_event(event, self)
            
            # If UI handled the event, skip further processing
            if ui_handled:
                continue
            
            # Handle game-specific events
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if self.game_started and self.menu_system:
                        # Toggle menu during game
                        if self.menu_system.visible:
                            self.menu_system.visible = False  # ✅ FIXED
                        else:
                            self.menu_system.state = MenuState.IN_GAME
                            self.menu_system.visible = True  # ✅ FIXED
                    else:
                        self.running = False
                
                elif event.key == pygame.K_F1:
                    # Toggle help
                    if self.menu_system:
                        self.menu_system.toggle_help()
                
                elif event.key == pygame.K_r:
                    if self.game_started:
                        self._restart_game()
            
            # ✅ CRITICAL FIX: Pass events to active scene ONLY when game is started and menu is hidden
            if (self.game_started and self.active_scene and 
                (not self.menu_system or not self.menu_system.visible)):
                
                # Try scene's handle_event method first
                scene_handled = False
                if hasattr(self.active_scene, 'handle_event'):
                    scene_handled = self.active_scene.handle_event(event)
                
                # If scene didn't handle it, try legacy event handling
                if not scene_handled and hasattr(self.active_scene, '_handle_events'):
                    original_get = pygame.event.get
                    pygame.event.get = lambda: [event]
                    try:
                        self.active_scene._handle_events()
                    except:
                        pass  # Ignore errors in legacy event handling
                    finally:
                        pygame.event.get = original_get
    
    def _render(self) -> None:
        """Render the game with UI overlay"""
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        
        # Render 3D scene
        if self.active_scene:
            self.active_scene.render()
        
        # Render UI overlay if menu is visible
        if self.menu_system and self.menu_system.visible:
            # Switch to 2D rendering for UI
            self._setup_2d_rendering()
            
            # Create pygame surface for UI
            ui_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
            ui_surface.fill((0, 255, 0, 120))  # TEMP: translucent green to prove the path

            
            # Render menu system
            self.menu_system.render_overlay(ui_surface)
            
            # Convert pygame surface to OpenGL texture and render
            self._render_pygame_surface(ui_surface)
            
            # Restore 3D rendering
            self._restore_3d_rendering()
        
        pygame.display.flip()
    
    def _setup_2d_rendering(self) -> None:
        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, self.width, self.height, 0, -1, 1)

        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()

        # Make the 2D UI pass independent from 3D state
        try:
            glUseProgram(0)  # if a shader was left bound, unbind it
        except Exception:
            pass
        glDisable(GL_DEPTH_TEST)
        glDisable(GL_CULL_FACE)
        glDisable(GL_LIGHTING)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        
    def _restore_3d_rendering(self) -> None:
        """Restore OpenGL for 3D rendering"""
        glEnable(GL_DEPTH_TEST)
        glDisable(GL_BLEND)
        
        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        glPopMatrix()
    
    def _render_pygame_surface(self, surface: pygame.Surface) -> None:
        w, h = surface.get_size()

        # Ensure correct byte alignment (important for many widths)
        glPixelStorei(GL_UNPACK_ALIGNMENT, 1)

        raw = pygame.image.tostring(surface, 'RGBA')  # surface is already top-left origin

        glEnable(GL_TEXTURE_2D)
        tex = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, tex)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, raw)

        glColor4f(1, 1, 1, 1)

        # If your UI looks vertically flipped, swap the v coords (0<->1)
        glBegin(GL_QUADS)
        glTexCoord2f(0.0, 0.0); glVertex2f(0,   0)
        glTexCoord2f(1.0, 0.0); glVertex2f(w,   0)
        glTexCoord2f(1.0, 1.0); glVertex2f(w,   h)
        glTexCoord2f(0.0, 1.0); glVertex2f(0,   h)
        glEnd()

        glDeleteTextures([tex])
        glDisable(GL_TEXTURE_2D)

    
    def init(self) -> None:
        """Initialize the game (public method)"""
        try:
            self._init_game()
        except Exception as e:
            print(f"Error initializing game: {e}")
            sys.exit(1)
    
    def update(self) -> None:
        """Update the game (public method) - FIXED"""
        try:
            # ✅ CRITICAL: Handle events first
            self._handle_events()
            
            # Only update game logic when playing and menu is hidden
            if (self.game_started and 
                (not self.menu_system or not self.menu_system.visible)):
                self._update_game()
            
            # Always render (shows menu or game)
            self._render()
            
        except Exception as e:
            print(f"Error updating game: {e}")
            # Don't exit on update errors in production
    
    def run(self) -> None:
        """Main game loop - DEPRECATED (use main.py loop instead)"""
        while self.running:
            self.update()
            self.clock.tick(self.fps)
        
        self.cleanup()
    
    def cleanup(self) -> None:
        """Clean up resources"""
        if self.active_scene:
            self.active_scene.cleanup()
        
        pygame.quit()