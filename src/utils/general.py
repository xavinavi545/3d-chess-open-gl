"""
General utility functions for Chess 3D OpenGL
Equivalent to general.ts but adapted for numpy/OpenGL instead of Three.js/Cannon.js
"""

import numpy as np
from typing import Tuple, List, Any, Optional
import math


def convert_to_world_position(local_pos: Tuple[float, float, float]) -> np.ndarray:
    """
    Convert local position to world position
    Equivalent to convertCannonEsVector() but for our coordinate system
    
    Args:
        local_pos: Local position tuple (x, y, z)
        
    Returns:
        World position as numpy array
    """
    return np.array(local_pos, dtype=np.float32)


def convert_to_local_position(world_pos: np.ndarray) -> Tuple[float, float, float]:
    """
    Convert world position to local position
    Equivalent to convertThreeVector() but for our coordinate system
    
    Args:
        world_pos: World position as numpy array
        
    Returns:
        Local position tuple (x, y, z)
    """
    return tuple(world_pos.astype(float))


def normalize_vector(vector: np.ndarray) -> np.ndarray:
    """
    Normalize a vector to unit length
    
    Args:
        vector: Vector to normalize
        
    Returns:
        Normalized vector
    """
    norm = np.linalg.norm(vector)
    if norm == 0:
        return vector
    return vector / norm


def distance_3d(pos1: np.ndarray, pos2: np.ndarray) -> float:
    """
    Calculate 3D distance between two positions
    
    Args:
        pos1: First position
        pos2: Second position
        
    Returns:
        Distance between positions
    """
    return np.linalg.norm(pos2 - pos1)


def center_middle(obj: Any) -> None:
    """
    Center object to middle position
    Equivalent to centerMiddle() in TypeScript but simplified for our objects
    
    Args:
        obj: Object to center (must have position attribute)
    """
    if not hasattr(obj, 'position'):
        return
    
    # Get object bounds (simplified - would calculate actual bounds in real implementation)
    if hasattr(obj, 'children') and obj.children:
        # Calculate center from children positions
        positions = []
        for child in obj.children:
            if hasattr(child, 'position'):
                positions.append(child.position)
        
        if positions:
            center = np.mean(positions, axis=0)
            offset = -center
            
            # Apply offset to center the object
            obj.position += offset
    else:
        # Simple centering - move to origin
        if hasattr(obj, 'scale'):
            size = getattr(obj, 'scale', np.array([1.0, 1.0, 1.0]))
            obj.position = -size / 2.0
        else:
            obj.position = np.array([0.0, 0.0, 0.0])


def clamp(value: float, min_val: float, max_val: float) -> float:
    """
    Clamp value between min and max
    
    Args:
        value: Value to clamp
        min_val: Minimum value
        max_val: Maximum value
        
    Returns:
        Clamped value
    """
    return max(min_val, min(max_val, value))


def lerp(a: float, b: float, t: float) -> float:
    """
    Linear interpolation between two values
    
    Args:
        a: Start value
        b: End value
        t: Interpolation factor (0.0 to 1.0)
        
    Returns:
        Interpolated value
    """
    return a + (b - a) * clamp(t, 0.0, 1.0)


def degrees_to_radians(degrees: float) -> float:
    """Convert degrees to radians"""
    return degrees * math.pi / 180.0


def radians_to_degrees(radians: float) -> float:
    """Convert radians to degrees"""
    return radians * 180.0 / math.pi


def create_transformation_matrix(position: np.ndarray, 
                                rotation: np.ndarray, 
                                scale: np.ndarray) -> np.ndarray:
    """
    Create 4x4 transformation matrix
    
    Args:
        position: Translation vector
        rotation: Rotation vector (Euler angles in radians)
        scale: Scale vector
        
    Returns:
        4x4 transformation matrix
    """
    # Create individual matrices
    translation = np.eye(4)
    translation[:3, 3] = position
    
    # Rotation matrices (simplified - only Y rotation for now)
    rotation_y = np.eye(4)
    cos_y, sin_y = math.cos(rotation[1]), math.sin(rotation[1])
    rotation_y[0, 0] = cos_y
    rotation_y[0, 2] = sin_y
    rotation_y[2, 0] = -sin_y
    rotation_y[2, 2] = cos_y
    
    # Scale matrix
    scale_matrix = np.eye(4)
    scale_matrix[0, 0] = scale[0]
    scale_matrix[1, 1] = scale[1]
    scale_matrix[2, 2] = scale[2]
    
    # Combine matrices: T * R * S
    return translation @ rotation_y @ scale_matrix


def apply_transformation_matrix(matrix: np.ndarray) -> None:
    """
    Apply transformation matrix to OpenGL
    
    Args:
        matrix: 4x4 transformation matrix
    """
    from OpenGL.GL import glMultMatrixf
    
    # OpenGL expects column-major order
    gl_matrix = matrix.T.flatten().astype(np.float32)
    glMultMatrixf(gl_matrix)


def get_forward_vector(rotation_y: float) -> np.ndarray:
    """
    Get forward vector from Y rotation
    
    Args:
        rotation_y: Y rotation in radians
        
    Returns:
        Forward vector (unit length)
    """
    return np.array([
        math.sin(rotation_y),
        0.0,
        -math.cos(rotation_y)
    ])


def get_right_vector(rotation_y: float) -> np.ndarray:
    """
    Get right vector from Y rotation
    
    Args:
        rotation_y: Y rotation in radians
        
    Returns:
        Right vector (unit length)
    """
    return np.array([
        math.cos(rotation_y),
        0.0,
        math.sin(rotation_y)
    ])