"""
Base Group class for Chess 3D OpenGL
Equivalent to BaseGroup.ts but adapted for Python/OpenGL
"""

from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
import numpy as np
from OpenGL.GL import *


class BaseGroup(ABC):
    """
    Abstract base class for grouped 3D objects
    Equivalent to Three.js Group but for OpenGL rendering
    """
    
    def __init__(self, name: str):
        """Initialize base group with name"""
        self.name = name
        
        # Transform properties (equivalent to Three.js Object3D)
        self.position = np.array([0.0, 0.0, 0.0], dtype=np.float32)
        self.rotation = np.array([0.0, 0.0, 0.0], dtype=np.float32)
        self.scale = np.array([1.0, 1.0, 1.0], dtype=np.float32)
        
        # Hierarchy (equivalent to Three.js Group)
        self.children: List['BaseGroup'] = []
        self.parent: Optional['BaseGroup'] = None
        
        # OpenGL resources
        self.vertex_buffers: List[int] = []
        self.textures: List[int] = []
        self.materials: List[Dict[str, Any]] = []
        
        # Physics body placeholder (equivalent to Cannon.js Body)
        self.body: Optional[Dict[str, Any]] = None
        
        # Visibility and state
        self.visible = True
        self.disposed = False
    
    def add(self, child: 'BaseGroup') -> None:
        """
        Add child object to this group
        Equivalent to Three.js Group.add()
        """
        if child in self.children:
            return
        
        # Remove from previous parent
        if child.parent:
            child.parent.remove(child)
        
        # Add to this group
        child.parent = self
        self.children.append(child)
    
    def remove(self, child: 'BaseGroup') -> None:
        """
        Remove child object from this group
        Equivalent to Three.js Group.remove()
        """
        if child in self.children:
            child.parent = None
            self.children.remove(child)
    
    def get_object_by_name(self, name: str) -> Optional['BaseGroup']:
        """
        Find object by name in hierarchy
        Equivalent to Three.js Object3D.getObjectByName()
        """
        if self.name == name:
            return self
        
        for child in self.children:
            result = child.get_object_by_name(name)
            if result:
                return result
        
        return None
    
    def get_object_by_id(self, object_id: int) -> Optional['BaseGroup']:
        """
        Find object by ID in hierarchy
        Equivalent to Three.js Object3D.getObjectById()
        """
        if hasattr(self, 'id') and self.id == object_id:
            return self
        
        for child in self.children:
            result = child.get_object_by_id(object_id)
            if result:
                return result
        
        return None
    
    def traverse(self, callback) -> None:
        """
        Traverse hierarchy and apply callback
        Equivalent to Three.js Object3D.traverse()
        """
        callback(self)
        
        for child in self.children:
            child.traverse(callback)
    
    def apply_transform(self) -> None:
        """Apply transformation matrix to OpenGL"""
        glPushMatrix()
        
        # Apply translation
        glTranslatef(self.position[0], self.position[1], self.position[2])
        
        # Apply rotation (in degrees)
        if self.rotation[0] != 0:
            glRotatef(np.degrees(self.rotation[0]), 1, 0, 0)
        if self.rotation[1] != 0:
            glRotatef(np.degrees(self.rotation[1]), 0, 1, 0)
        if self.rotation[2] != 0:
            glRotatef(np.degrees(self.rotation[2]), 0, 0, 1)
        
        # Apply scale
        glScalef(self.scale[0], self.scale[1], self.scale[2])
    
    def restore_transform(self) -> None:
        """Restore previous transformation matrix"""
        glPopMatrix()
    
    def render(self) -> None:
        """
        Render this group and all children
        This is the main rendering method
        """
        if not self.visible or self.disposed:
            return
        
        self.apply_transform()
        
        # Render this object (implemented by subclasses)
        self.render_self()
        
        # Render children
        for child in self.children:
            child.render()
        
        self.restore_transform()
    
    @abstractmethod
    def render_self(self) -> None:
        """
        Render this object specifically
        Must be implemented by subclasses
        """
        pass
    
    def update(self) -> None:
        """
        Update this object and all children
        Can be overridden by subclasses
        """
        self.update_self()
        
        for child in self.children:
            child.update()
    
    def update_self(self) -> None:
        """
        Update this object specifically
        Can be overridden by subclasses
        """
        pass
    
    def _dispose_opengl_resources(self) -> None:
        """Dispose OpenGL resources"""
        # Delete vertex buffers
        if self.vertex_buffers:
            for vbo in self.vertex_buffers:
                if glIsBuffer(vbo):
                    glDeleteBuffers(1, [vbo])
            self.vertex_buffers.clear()
        
        # Delete textures
        if self.textures:
            for texture in self.textures:
                if glIsTexture(texture):
                    glDeleteTextures([texture])
            self.textures.clear()
        
        # Clear materials
        self.materials.clear()
    
    def dispose(self) -> None:
        """
        Dispose of this object and all its resources
        Equivalent to Three.js Object3D.dispose() but more comprehensive
        """
        if self.disposed:
            return
        
        # Dispose children first
        for child in self.children[:]:  # Copy list to avoid modification during iteration
            child.dispose()
        
        # Remove from parent
        if self.parent:
            self.parent.remove(self)
        
        # Dispose OpenGL resources
        self._dispose_opengl_resources()
        
        # Clear references
        self.children.clear()
        self.parent = None
        self.body = None
        
        self.disposed = True
    
    def set_position(self, x: float, y: float, z: float) -> None:
        """Set position"""
        self.position[0] = x
        self.position[1] = y
        self.position[2] = z
    
    def set_rotation(self, x: float, y: float, z: float) -> None:
        """Set rotation in radians"""
        self.rotation[0] = x
        self.rotation[1] = y
        self.rotation[2] = z
    
    def set_scale(self, x: float, y: float, z: float) -> None:
        """Set scale"""
        self.scale[0] = x
        self.scale[1] = y
        self.scale[2] = z
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name='{self.name}', children={len(self.children)})"