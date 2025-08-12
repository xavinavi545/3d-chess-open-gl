"""
Global type definitions for Chess 3D OpenGL
Equivalent to global.d.ts in TypeScript
Contains shared types used across the entire application
"""

from typing import TypeVar, Any, Dict, List, Tuple, Union, Optional, Protocol
from dataclasses import dataclass
import numpy as np

# Type aliases equivalent to global TypeScript types

# ID type for object identification (equivalent to Id type)
Id = int

# Color types for OpenGL
ColorRGB = Tuple[float, float, float]
ColorRGBA = Tuple[float, float, float, float]
ColorHex = str

# Position and transformation types
Position2D = Tuple[float, float]
Position3D = Tuple[float, float, float]
Vector3D = np.ndarray
Matrix4x4 = np.ndarray

# Generic types
T = TypeVar('T')
K = TypeVar('K')
V = TypeVar('V')

# Event types
EventCallback = callable
MousePosition = Tuple[int, int]

# OpenGL types
GLBuffer = int
GLTexture = int
GLShader = int
GLProgram = int

# File and resource types
FilePath = str
AssetPath = str
ModelPath = str

@dataclass
class Bounds3D:
    """3D bounding box"""
    min: Position3D
    max: Position3D
    
    @property
    def center(self) -> Position3D:
        """Get center point"""
        return tuple((np.array(self.min) + np.array(self.max)) / 2.0)
    
    @property
    def size(self) -> Position3D:
        """Get size dimensions"""
        return tuple(np.array(self.max) - np.array(self.min))

@dataclass
class Transform3D:
    """3D transformation data"""
    position: Position3D = (0.0, 0.0, 0.0)
    rotation: Position3D = (0.0, 0.0, 0.0)  # Euler angles in radians
    scale: Position3D = (1.0, 1.0, 1.0)

# Protocol for renderable objects
class Renderable(Protocol):
    """Protocol for objects that can be rendered"""
    
    def render(self) -> None:
        """Render the object"""
        ...
    
    def update(self) -> None:
        """Update the object"""
        ...
    
    def dispose(self) -> None:
        """Dispose the object"""
        ...

# Protocol for objects with user data
class UserDataObject(Protocol):
    """Protocol for objects with user data (equivalent to Three.js Object3D.userData)"""
    
    user_data: Dict[str, Any]

# Protocol for 3D objects
class Object3D(Protocol):
    """Protocol for 3D objects"""
    
    position: Vector3D
    rotation: Vector3D
    scale: Vector3D
    visible: bool
    
    def set_position(self, x: float, y: float, z: float) -> None: ...
    def set_rotation(self, x: float, y: float, z: float) -> None: ...
    def set_scale(self, x: float, y: float, z: float) -> None: ...

# Configuration types
@dataclass
class WindowConfig:
    """Window configuration"""
    width: int = 1200
    height: int = 800
    title: str = "Chess 3D OpenGL"
    fullscreen: bool = False
    vsync: bool = True
    resizable: bool = True

@dataclass
class RenderConfig:
    """Rendering configuration"""
    enable_shadows: bool = True
    enable_antialiasing: bool = True
    enable_vsync: bool = True
    max_fps: int = 60
    background_color: ColorRGBA = (0.1, 0.1, 0.2, 1.0)

@dataclass
class GameConfig:
    """Game configuration"""
    show_grid: bool = False
    show_light_helpers: bool = False
    enable_physics_debug: bool = False
    ai_difficulty: int = 3
    player_color: Optional[bool] = None  # None = random, True = white, False = black

# Error and result types
class GameError(Exception):
    """Base exception for game errors"""
    pass

class LoadingError(GameError):
    """Error during asset loading"""
    pass

class RenderError(GameError):
    """Error during rendering"""
    pass

class ChessError(GameError):
    """Error in chess logic"""
    pass

# Success/Error result type
@dataclass
class Result:
    """Generic result type"""
    success: bool
    data: Any = None
    error: Optional[str] = None
    
    @classmethod
    def ok(cls, data: Any = None) -> 'Result':
        """Create successful result"""
        return cls(success=True, data=data)
    
    @classmethod
    def error(cls, message: str) -> 'Result':
        """Create error result"""
        return cls(success=False, error=message)

# Asset loading types
@dataclass
class AssetInfo:
    """Asset information"""
    path: str
    type: str  # 'model', 'texture', 'audio', etc.
    size: int = 0
    loaded: bool = False
    error: Optional[str] = None

# Input types
@dataclass
class MouseState:
    """Mouse input state"""
    position: MousePosition
    left_button: bool = False
    right_button: bool = False
    middle_button: bool = False
    wheel_delta: int = 0

@dataclass
class KeyboardState:
    """Keyboard input state"""
    pressed_keys: set = None
    
    def __post_init__(self):
        if self.pressed_keys is None:
            self.pressed_keys = set()

# Performance monitoring
@dataclass
class PerformanceStats:
    """Performance statistics"""
    fps: float = 0.0
    frame_time: float = 0.0
    render_time: float = 0.0
    update_time: float = 0.0
    memory_usage: float = 0.0
    objects_rendered: int = 0

# Constants
DEFAULT_WINDOW_CONFIG = WindowConfig()
DEFAULT_RENDER_CONFIG = RenderConfig()
DEFAULT_GAME_CONFIG = GameConfig()

# Type unions for flexibility
AnyNumber = Union[int, float]
AnyPosition = Union[Position2D, Position3D]
AnyColor = Union[ColorRGB, ColorRGBA, ColorHex]
AnyCallback = Union[EventCallback, callable]

# Utility type for optional values
OptionalValue = Optional[T]