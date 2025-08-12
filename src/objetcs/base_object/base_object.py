"""
Base Object class for Chess 3D OpenGL
Equivalent to BaseObject.ts but adapted for Python/OpenGL
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, Tuple
import os
import numpy as np
from OpenGL.GL import *

from ...logic.loading_manager.loading_manager import CustomLoadingManager


class BaseObject(ABC):
    """
    Abstract base class for individual 3D objects
    Equivalent to Three.js Object3D but for OpenGL rendering
    """
    
    def __init__(self, name: str, model_name: Optional[str] = None):
        """
        Initialize base object
        
        Args:
            name: Object name
            model_name: Path to 3D model file (GLB/GLTF)
        """
        self.name = name
        self.model_name = model_name
        
        # Add parent attribute (needed by chess system)
        self.parent = None
        
        # Transform properties
        self.position = np.array([0.0, 0.0, 0.0], dtype=np.float32)
        self.rotation = np.array([0.0, 0.0, 0.0], dtype=np.float32)
        self.scale = np.array([1.0, 1.0, 1.0], dtype=np.float32)
        
        # Model data (equivalent to GLTF in Three.js)
        self.model: Optional[Dict[str, Any]] = None
        self.vertices: Optional[np.ndarray] = None
        self.indices: Optional[np.ndarray] = None
        self.normals: Optional[np.ndarray] = None
        self.texcoords: Optional[np.ndarray] = None
        
        # OpenGL resources
        self.vao: Optional[int] = None  # Vertex Array Object
        self.vbo: Optional[int] = None  # Vertex Buffer Object
        self.ebo: Optional[int] = None  # Element Buffer Object
        self.texture_id: Optional[int] = None
        
        # Physics body (placeholder for Cannon.js equivalent)
        self.body: Optional[Dict[str, Any]] = None
        
        # State
        self.visible = True
        self.loaded = False
        self.disposed = False
    
    def init_model(self, loader: CustomLoadingManager) -> Dict[str, Any]:
        """
        Initialize and load 3D model
        Equivalent to initModel() in TypeScript but returns dict instead of Promise
        
        Args:
            loader: Loading manager instance
            
        Returns:
            Model data dictionary
        """
        if not self.model_name:
            print(f"Warning: No model specified for {self.name}")
            return self._create_default_model()
        
        if not os.path.exists(self.model_name):
            print(f"Warning: Model file not found: {self.model_name}")
            return self._create_default_model()
        
        try:
            # Start loading process
            loader.item_start(self.model_name)
            
            # Load model (this would be where GLB parsing happens)
            model_data = self._load_model_file(self.model_name)
            
            if model_data:
                self.model = model_data
                self._setup_opengl_buffers()
                self.loaded = True
                loader.item_end(self.model_name)
                print(f"✅ Loaded model: {os.path.basename(self.model_name)}")
            else:
                raise Exception(f"Failed to parse model: {self.model_name}")
                
        except Exception as e:
            print(f"❌ Error loading model {self.model_name}: {e}")
            loader.item_error(self.model_name, str(e))
            
            # Fallback to default model
            self.model = self._create_default_model()
            self._setup_opengl_buffers()
            self.loaded = True
        
        return self.model
    
    def _load_model_file(self, file_path: str) -> Optional[Dict[str, Any]]:
        """
        Load model from file (GLB/GLTF) using Trimesh instead of pyassimp
        """
        try:
            # Import trimesh instead of pyassimp
            import trimesh
            
            print(f"🔧 Loading with Trimesh: {file_path}")
            
            # Load with trimesh
            scene = trimesh.load(file_path)
            
            # Handle different return types
            if isinstance(scene, trimesh.Scene):
                # Multiple meshes - combine them
                vertices_list = []
                indices_list = []
                normals_list = []
                vertex_offset = 0
                
                for geometry in scene.geometry.values():
                    if isinstance(geometry, trimesh.Trimesh):
                        # Get mesh data
                        mesh_vertices = geometry.vertices.astype(np.float32).flatten()
                        mesh_indices = geometry.faces.astype(np.uint32).flatten() + vertex_offset
                        mesh_normals = geometry.vertex_normals.astype(np.float32).flatten()
                        
                        vertices_list.append(mesh_vertices)
                        indices_list.append(mesh_indices)
                        normals_list.append(mesh_normals)
                        
                        vertex_offset += len(geometry.vertices)
                
                # Combine all meshes
                if vertices_list:
                    vertices = np.concatenate(vertices_list)
                    indices = np.concatenate(indices_list)
                    normals = np.concatenate(normals_list)
                else:
                    raise Exception("No valid meshes found in scene")
                    
            elif isinstance(scene, trimesh.Trimesh):
                # Single mesh
                vertices = scene.vertices.astype(np.float32).flatten()
                indices = scene.faces.astype(np.uint32).flatten()
                normals = scene.vertex_normals.astype(np.float32).flatten()
            else:
                raise Exception(f"Unknown trimesh result type: {type(scene)}")
            
            model_data = {
                'vertices': vertices,
                'indices': indices,
                'normals': normals,
                'scene': {
                    'name': os.path.basename(file_path),
                    'mesh_count': 1 if isinstance(scene, trimesh.Trimesh) else len(scene.geometry)
                }
            }
            
            # Store arrays for rendering
            self.vertices = model_data['vertices']
            self.indices = model_data['indices'] 
            self.normals = model_data['normals']
            
            return model_data
            
        except ImportError:
            print("❌ Trimesh not available, using default model")
            return None
        except Exception as e:
            print(f"❌ Error loading model with trimesh: {e}")
            return None
    
    def _create_default_model(self) -> Dict[str, Any]:
        """
        Create a default cube model when GLB loading fails
        """
        # Default cube vertices
        vertices = np.array([
            # Front face
            -0.5, -0.5,  0.5,  0.5, -0.5,  0.5,  0.5,  0.5,  0.5, -0.5,  0.5,  0.5,
            # Back face
            -0.5, -0.5, -0.5, -0.5,  0.5, -0.5,  0.5,  0.5, -0.5,  0.5, -0.5, -0.5,
            # Top face
            -0.5,  0.5, -0.5, -0.5,  0.5,  0.5,  0.5,  0.5,  0.5,  0.5,  0.5, -0.5,
            # Bottom face
            -0.5, -0.5, -0.5,  0.5, -0.5, -0.5,  0.5, -0.5,  0.5, -0.5, -0.5,  0.5,
            # Right face
             0.5, -0.5, -0.5,  0.5,  0.5, -0.5,  0.5,  0.5,  0.5,  0.5, -0.5,  0.5,
            # Left face
            -0.5, -0.5, -0.5, -0.5, -0.5,  0.5, -0.5,  0.5,  0.5, -0.5,  0.5, -0.5,
        ], dtype=np.float32)
        
        indices = np.array([
            0,  1,  2,  0,  2,  3,    # Front
            4,  5,  6,  4,  6,  7,    # Back
            8,  9, 10,  8, 10, 11,    # Top
            12, 13, 14, 12, 14, 15,   # Bottom
            16, 17, 18, 16, 18, 19,   # Right
            20, 21, 22, 20, 22, 23    # Left
        ], dtype=np.uint32)
        
        normals = np.array([
            # Front face normals
            0, 0, 1,  0, 0, 1,  0, 0, 1,  0, 0, 1,
            # Back face normals
            0, 0, -1, 0, 0, -1, 0, 0, -1, 0, 0, -1,
            # Top face normals
            0, 1, 0,  0, 1, 0,  0, 1, 0,  0, 1, 0,
            # Bottom face normals
            0, -1, 0, 0, -1, 0, 0, -1, 0, 0, -1, 0,
            # Right face normals
            1, 0, 0,  1, 0, 0,  1, 0, 0,  1, 0, 0,
            # Left face normals
            -1, 0, 0, -1, 0, 0, -1, 0, 0, -1, 0, 0,
        ], dtype=np.float32)
        
        # Store arrays
        self.vertices = vertices
        self.indices = indices
        self.normals = normals
        
        return {
            'vertices': vertices,
            'indices': indices,
            'normals': normals,
            'scene': {
                'name': f'default_cube_{self.name}',
                'mesh_count': 1
            }
        }
    
    def _setup_opengl_buffers(self) -> None:
        """Setup OpenGL buffers for rendering"""
        if self.vertices is None:
            return
        
        # Generate and bind VAO
        self.vao = glGenVertexArrays(1)
        glBindVertexArray(self.vao)
        
        # Generate and setup VBO for vertices
        self.vbo = glGenBuffers(1)
        glBindBuffer(GL_ARRAY_BUFFER, self.vbo)
        glBufferData(GL_ARRAY_BUFFER, self.vertices.nbytes, self.vertices, GL_STATIC_DRAW)
        
        # Setup vertex attributes (position)
        glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 3 * 4, None)  # 3 floats per vertex
        glEnableVertexAttribArray(0)
        
        # Setup normals if available
        if self.normals is not None and len(self.normals) > 0:
            normals_vbo = glGenBuffers(1)
            glBindBuffer(GL_ARRAY_BUFFER, normals_vbo)
            glBufferData(GL_ARRAY_BUFFER, self.normals.nbytes, self.normals, GL_STATIC_DRAW)
            
            glVertexAttribPointer(1, 3, GL_FLOAT, GL_FALSE, 3 * 4, None)
            glEnableVertexAttribArray(1)
        
        # Generate and setup EBO for indices
        if self.indices is not None and len(self.indices) > 0:
            self.ebo = glGenBuffers(1)
            glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, self.ebo)
            glBufferData(GL_ELEMENT_ARRAY_BUFFER, self.indices.nbytes, self.indices, GL_STATIC_DRAW)
        
        # Unbind
        glBindVertexArray(0)
    
    def apply_transform(self) -> None:
        """Apply transformation matrix"""
        glPushMatrix()
        
        # Apply translation
        glTranslatef(self.position[0], self.position[1], self.position[2])
        
        # Apply rotation
        if self.rotation[0] != 0:
            glRotatef(np.degrees(self.rotation[0]), 1, 0, 0)
        if self.rotation[1] != 0:
            glRotatef(np.degrees(self.rotation[1]), 0, 1, 0)
        if self.rotation[2] != 0:
            glRotatef(np.degrees(self.rotation[2]), 0, 0, 1)
        
        # Apply scale
        glScalef(self.scale[0], self.scale[1], self.scale[2])
    
    def restore_transform(self) -> None:
        """Restore transformation matrix"""
        glPopMatrix()
    
    def render(self) -> None:
        """
        Render this object
        """
        if not self.visible or self.disposed or not self.loaded:
            return
        
        self.apply_transform()
        self.render_self()
        self.restore_transform()
    
    def render_self(self) -> None:
        """
        Render this object's geometry
        Can be overridden by subclasses
        """
        if not self.vao or not self.loaded:
            return
        
        glBindVertexArray(self.vao)
        
        if self.ebo and self.indices is not None:
            # Render with indices
            glDrawElements(GL_TRIANGLES, len(self.indices), GL_UNSIGNED_INT, None)
        elif self.vertices is not None:
            # Render without indices
            glDrawArrays(GL_TRIANGLES, 0, len(self.vertices) // 3)
        
        glBindVertexArray(0)
    
    def update_self(self) -> None:
        """
        Update object - can be overridden by subclasses
        Default implementation does nothing
        """
        pass
    
    def dispose(self) -> None:
        """
        Dispose of this object and free resources
        Equivalent to dispose() in TypeScript but more comprehensive
        """
        if self.disposed:
            return
        
        # Delete OpenGL resources
        if self.vao:
            glDeleteVertexArrays(1, [self.vao])
            self.vao = None
        
        if self.vbo:
            glDeleteBuffers(1, [self.vbo])
            self.vbo = None
        
        if self.ebo:
            glDeleteBuffers(1, [self.ebo])
            self.ebo = None
        
        if self.texture_id:
            glDeleteTextures([self.texture_id])
            self.texture_id = None
        
        # Clear arrays
        self.vertices = None
        self.indices = None
        self.normals = None
        self.texcoords = None
        
        # Clear model data
        self.model = None
        self.body = None
        
        self.disposed = True
    
    def set_position(self, x: float, y: float, z: float) -> None:
        """Set object position"""
        self.position[0] = x
        self.position[1] = y
        self.position[2] = z
    
    def set_rotation(self, x: float, y: float, z: float) -> None:
        """Set object rotation in radians"""
        self.rotation[0] = x
        self.rotation[1] = y
        self.rotation[2] = z
    
    def set_scale(self, x: float, y: float, z: float) -> None:
        """Set object scale"""
        self.scale[0] = x
        self.scale[1] = y
        self.scale[2] = z
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(name='{self.name}', loaded={self.loaded})"