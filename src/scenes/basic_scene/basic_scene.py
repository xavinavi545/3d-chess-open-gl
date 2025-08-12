"""
Basic Scene for Chess 3D OpenGL
Abstract base scene class equivalent to BasicScene.ts
Includes types from types.ts
"""

import pygame
import math
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Tuple, Callable
from dataclasses import dataclass
import numpy as np
from OpenGL.GL import *
from OpenGL.GLU import *

from ...logic.loading_manager.loading_manager import CustomLoadingManager
from ...logic.chess_game_engine.types import OnEndGame


# Types from types.ts (embedded in this file like we did with pieces)

@dataclass
class BasicSceneOptions:
    """
    Basic scene configuration options
    Equivalent to BasicSceneOptions interface in TypeScript
    """
    add_grid_helper: bool = False
    light_helpers: bool = False
    cannon_debugger: bool = False


@dataclass
class BasicSceneProps:
    """
    Properties for basic scene initialization  
    Equivalent to BasicSceneProps interface in TypeScript
    """
    loading_manager: CustomLoadingManager
    options: BasicSceneOptions


@dataclass
class LightOptions:
    """
    Light configuration options
    Equivalent to LightOptions interface in TypeScript
    """
    color: Tuple[float, float, float] = (1.0, 1.0, 1.0)  # RGB
    position: Tuple[float, float, float] = (0.0, 5.0, 0.0)  # World position
    intensity: float = 1.0
    look_at: Optional[Tuple[float, float, float]] = None
    cast_shadow: bool = False


# Camera class for 3D view management

class Camera:
    """
    3D Camera equivalent to Three.js PerspectiveCamera
    """
    
    def __init__(self, fov: float = 35, aspect: float = 1.0, near: float = 0.1, far: float = 1000.0):
        self.fov = fov
        self.aspect = aspect
        self.near = near
        self.far = far
        
        # Position and orientation
        self.position = np.array([0.0, 0.0, 0.0])
        self.target = np.array([0.0, 0.0, 0.0])
        self.up = np.array([0.0, 1.0, 0.0])
        
        # For orbit controls
        self.distance = 10.0
        self.azimuth = 0.0  # Horizontal rotation
        self.polar = math.pi / 4  # Vertical rotation
        
    def set_position(self, x: float, y: float, z: float) -> None:
        """Set camera position"""
        self.position[0] = x
        self.position[1] = y  
        self.position[2] = z
        
    def look_at(self, x: float, y: float, z: float) -> None:
        """Set camera target"""
        self.target[0] = x
        self.target[1] = y
        self.target[2] = z
        
    def update_projection_matrix(self, width: int, height: int) -> None:
        """Update projection matrix"""
        self.aspect = width / height
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(self.fov, self.aspect, self.near, self.far)
        glMatrixMode(GL_MODELVIEW)
        
    def apply_view_matrix(self) -> None:
        """Apply view transformation"""
        glLoadIdentity()
        gluLookAt(
            self.position[0], self.position[1], self.position[2],
            self.target[0], self.target[1], self.target[2],
            self.up[0], self.up[1], self.up[2]
        )


# Orbit Controls for camera manipulation

class OrbitControls:
    """
    Orbit controls equivalent to Three.js OrbitControls
    """
    
    def __init__(self, camera: Camera):
        self.camera = camera
        self.auto_rotate = False
        self.auto_rotate_speed = 0.5
        self.enable_zoom = True
        self.enable_pan = True
        self.enable_rotate = True
        
        # Mouse state
        self.mouse_buttons = {
            'left': True,   # Rotate
            'middle': True, # Pan  
            'right': True   # Zoom
        }
        
        # Internal state
        self._rotating = False
        self._panning = False
        self._zooming = False
        self._last_mouse_pos = (0, 0)
        
    def handle_mouse_down(self, button: int, pos: Tuple[int, int]) -> None:
        """Handle mouse button press"""
        self._last_mouse_pos = pos
        
        if button == 1:  # Left button - rotate
            self._rotating = self.enable_rotate and self.mouse_buttons.get('left', True)
        elif button == 2:  # Middle button - pan
            self._panning = self.enable_pan and self.mouse_buttons.get('middle', True)
        elif button == 3:  # Right button - zoom
            self._zooming = self.enable_zoom and self.mouse_buttons.get('right', True)
            
    def handle_mouse_up(self, button: int) -> None:
        """Handle mouse button release"""
        if button == 1:
            self._rotating = False
        elif button == 2:
            self._panning = False
        elif button == 3:
            self._zooming = False
            
    def handle_mouse_motion(self, pos: Tuple[int, int]) -> None:
        """Handle mouse movement"""
        if not any([self._rotating, self._panning, self._zooming]):
            return
            
        dx = pos[0] - self._last_mouse_pos[0]
        dy = pos[1] - self._last_mouse_pos[1]
        
        if self._rotating:
            self._rotate(dx, dy)
        elif self._panning:
            self._pan(dx, dy)
        elif self._zooming:
            self._zoom(dy)
            
        self._last_mouse_pos = pos
        
    def handle_wheel(self, wheel_y: int) -> None:
        """Handle mouse wheel - FIXED VERSION"""
        if self.enable_zoom:
            # INCREASED zoom sensitivity and better scaling
            zoom_speed = 2.0
            self._zoom(-wheel_y * zoom_speed)
            
    def _rotate(self, dx: float, dy: float) -> None:
        """Rotate camera around target"""
        sensitivity = 0.005
        self.camera.azimuth -= dx * sensitivity
        self.camera.polar = max(0.1, min(math.pi - 0.1, self.camera.polar - dy * sensitivity))
        self._update_camera_position()
        
    def _pan(self, dx: float, dy: float) -> None:
        """Pan camera"""
        sensitivity = 0.01
        # Simplified panning - move target
        self.camera.target[0] -= dx * sensitivity
        self.camera.target[1] += dy * sensitivity
        self._update_camera_position()
        
    def _zoom(self, delta: float) -> None:
        """Zoom camera - IMPROVED VERSION"""
        # MUCH better zoom range and sensitivity
        zoom_sensitivity = 0.5  # Increased from 0.1
        new_distance = self.camera.distance + (delta * zoom_sensitivity)
        
        # EXTENDED zoom range - can zoom much further out
        self.camera.distance = max(2.0, min(100.0, new_distance))  # Was max 50.0, now 100.0
        print(f"🔍 Zoom: distance = {self.camera.distance:.1f}")  # Debug info
        self._update_camera_position()
        
    def _update_camera_position(self) -> None:
        """Update camera position based on spherical coordinates"""
        x = self.camera.distance * math.sin(self.camera.polar) * math.cos(self.camera.azimuth)
        y = self.camera.distance * math.cos(self.camera.polar) 
        z = self.camera.distance * math.sin(self.camera.polar) * math.sin(self.camera.azimuth)
        
        self.camera.position[0] = self.camera.target[0] + x
        self.camera.position[1] = self.camera.target[1] + y
        self.camera.position[2] = self.camera.target[2] + z
        
    def update(self) -> None:
        """Update controls (called each frame)"""
        if self.auto_rotate:
            self.camera.azimuth += self.auto_rotate_speed * 0.01
            self._update_camera_position()


# Basic Scene class

class BasicScene(ABC):
    """
    Abstract base scene class equivalent to Three.js Scene + BasicScene.ts
    Provides camera, lighting, controls, and basic 3D scene functionality
    """
    
    def __init__(self, props: BasicSceneProps):
        """
        Initialize basic scene
        
        Args:
            props: Scene properties and configuration
        """
        self.props = props
        self.options = props.options
        self.loader = props.loading_manager
        
        # Scene properties
        self.width = 1200  # Default window width
        self.height = 800  # Default window height
        self.background_color = (0.937, 0.937, 0.937)  # Light gray (0xefefef)
        
        # Camera and controls
        self.camera: Optional[Camera] = None
        self.orbitals: Optional[OrbitControls] = None
        
        # Physics world placeholder (equivalent to Cannon.js World)
        self.world: Dict[str, Any] = {
            'gravity': [0, -9.82, 0],
            'allow_sleep': True,
            'bodies': []
        }
        
        # Lighting
        self.lights: List[Dict[str, Any]] = []
        self.light_helpers = self.options.light_helpers
        
        # Debugging
        self.cannon_debugger: Optional[Dict[str, Any]] = None
        self.grid_helper = self.options.add_grid_helper
        
        # Scene objects
        self.scene_objects: List[Any] = []
        
        # Event handling
        self.resize_callback: Optional[Callable] = None
        
        # Initialize scene
        self._setup_camera()
        self._setup_controls()
        self._setup_world()
        
        if self.options.add_grid_helper:
            self._setup_grid_helper()
            
        if self.options.cannon_debugger:
            self._setup_cannon_debugger()
    
    def _setup_camera(self) -> None:
        """Setup camera equivalent to setupCamera()"""
        self.camera = Camera(
            fov=35,
            aspect=self.width / self.height,
            near=0.1,
            far=1000
        )
        self.camera.set_position(0, 0, 0)
        
    def _setup_controls(self) -> None:
        """Setup orbit controls"""
        if self.camera:
            self.orbitals = OrbitControls(self.camera)
            # Disable zoom by default (equivalent to orbitals.enableZoom = false)
            self.orbitals.enable_zoom = False
            
    def _setup_world(self) -> None:
        """Setup physics world (placeholder for Cannon.js)"""
        # World is already initialized in __init__
        pass
        
    def _setup_grid_helper(self) -> None:
        """Setup grid helper (equivalent to GridHelper + AxesHelper)"""
        # Grid helper would be implemented as OpenGL line rendering
        print("🔧 Grid helper enabled")
        
    def _setup_cannon_debugger(self) -> None:
        """Setup physics debugger"""
        self.cannon_debugger = {
            'enabled': True,
            'wireframe': True
        }
        print("🔧 Physics debugger enabled")
        
    def add_window_resizing(self) -> None:
        """
        Add window resize handling
        Equivalent to addWindowResizing() in TypeScript
        """
        def resize_callback(new_width: int, new_height: int):
            self.width = new_width
            self.height = new_height
            if self.camera:
                self.camera.update_projection_matrix(new_width, new_height)
                
        self.resize_callback = resize_callback
        
    def setup_light(self, options: LightOptions) -> None:
        """
        Setup a light in the scene
        Equivalent to setupLight() in TypeScript
        """
        light = {
            'type': 'point',
            'color': options.color,
            'position': options.position,
            'intensity': options.intensity,
            'look_at': options.look_at,
            'cast_shadow': options.cast_shadow,
            'shadow_bias': 0.0001,
            'shadow_map_size': (2048, 2048)
        }
        
        self.lights.append(light)
        
        if self.light_helpers:
            print(f"💡 Light helper: {options.position}")
            
    def _apply_lights(self) -> None:
        """Apply all lights to OpenGL"""
        # Enable lighting
        glEnable(GL_LIGHTING)
        
        for i, light in enumerate(self.lights):
            if i >= 8:  # OpenGL supports max 8 lights
                break
                
            light_id = GL_LIGHT0 + i
            glEnable(light_id)
            
            # Set light properties
            position = (*light['position'], 1.0)  # Point light
            glLightfv(light_id, GL_POSITION, position)
            
            # Color = intensity * color
            color = tuple(c * light['intensity'] for c in light['color'])
            glLightfv(light_id, GL_DIFFUSE, (*color, 1.0))
            glLightfv(light_id, GL_AMBIENT, (0.1, 0.1, 0.1, 1.0))
            glLightfv(light_id, GL_SPECULAR, (*color, 1.0))
            
    def _render_grid_helper(self) -> None:
        """Render grid helper"""
        if not self.grid_helper:
            return
            
        glDisable(GL_LIGHTING)
        glColor3f(0.5, 0.5, 0.5)
        
        # Draw grid
        glBegin(GL_LINES)
        for i in range(-5, 6):
            # Horizontal lines
            glVertex3f(-5.0, 0.0, i)
            glVertex3f(5.0, 0.0, i)
            # Vertical lines  
            glVertex3f(i, 0.0, -5.0)
            glVertex3f(i, 0.0, 5.0)
        glEnd()
        
        # Draw axes
        glBegin(GL_LINES)
        # X axis (red)
        glColor3f(1.0, 0.0, 0.0)
        glVertex3f(0.0, 0.0, 0.0)
        glVertex3f(3.0, 0.0, 0.0)
        
        # Y axis (green)
        glColor3f(0.0, 1.0, 0.0)
        glVertex3f(0.0, 0.0, 0.0)
        glVertex3f(0.0, 3.0, 0.0)
        
        # Z axis (blue)
        glColor3f(0.0, 0.0, 1.0)
        glVertex3f(0.0, 0.0, 0.0)
        glVertex3f(0.0, 0.0, 3.0)
        glEnd()
        
        glEnable(GL_LIGHTING)
    
    def add(self, obj: Any) -> None:
        """Add object to scene"""
        self.scene_objects.append(obj)
        
    def remove(self, obj: Any) -> None:
        """Remove object from scene"""
        if obj in self.scene_objects:
            self.scene_objects.remove(obj)
            
    def get_object_by_id(self, object_id: int) -> Optional[Any]:
        """Get object by ID"""
        for obj in self.scene_objects:
            if hasattr(obj, 'id') and obj.id == object_id:
                return obj
        return None
        
    def handle_event(self, event: pygame.event.Event) -> bool:
        """
        Handle pygame events
        Returns True if event was handled
        """
        if not self.orbitals:
            return False
            
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.orbitals.handle_mouse_down(event.button, event.pos)
            return True
        elif event.type == pygame.MOUSEBUTTONUP:
            self.orbitals.handle_mouse_up(event.button)
            return True
        elif event.type == pygame.MOUSEMOTION:
            self.orbitals.handle_mouse_motion(event.pos)
            return True
        elif event.type == pygame.MOUSEWHEEL:
            self.orbitals.handle_wheel(event.y)
            return True
        elif event.type == pygame.VIDEORESIZE:
            if self.resize_callback:
                self.resize_callback(event.w, event.h)
            return True
            
        return False
        
    def render(self) -> None:
        """
        Render scene with BETTER depth and lighting
        """
        # Clear screen with proper depth
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glClearColor(0.9, 0.9, 0.9, 1.0)
        
        # Enable proper OpenGL state
        glEnable(GL_DEPTH_TEST)
        glDepthFunc(GL_LESS)
        
        # Setup camera
        if self.camera:
            self.camera.apply_view_matrix()
            
        # Apply lighting
        self._apply_lights()
        
        # Render grid helper (only if enabled)
        if self.grid_helper:
            self._render_grid_helper()
        
        # Render all scene objects
        for obj in self.scene_objects:
            if hasattr(obj, 'render'):
                obj.render()
    
    def update(self) -> None:
        """
        Update scene (equivalent to update() in TypeScript)
        """
        # Update orbit controls
        if self.orbitals:
            self.orbitals.update()
            
        # Update camera projection matrix
        if self.camera:
            self.camera.update_projection_matrix(self.width, self.height)
            
        # Update scene objects
        for obj in self.scene_objects:
            if hasattr(obj, 'update'):
                obj.update()
    
    def cleanup(self) -> None:
        """
        Cleanup scene resources
        Equivalent to cleanup() in TypeScript
        """
        # Clear scene objects
        for obj in self.scene_objects:
            if hasattr(obj, 'dispose'):
                obj.dispose()
        self.scene_objects.clear()
        
        # Clear lights
        self.lights.clear()
        
        # Clear callbacks
        self.resize_callback = None
        
        print("🧹 Basic scene cleaned up")
    
    # Abstract methods that must be implemented by subclasses
    
    @abstractmethod
    def init(self) -> None:
        """
        Initialize the scene
        Must be implemented by subclasses
        """
        pass
    
    @abstractmethod  
    def start(self, on_end_game: OnEndGame) -> None:
        """
        Start the scene/game
        Must be implemented by subclasses
        """
        pass