"""
OpenGL helper functions for Chess 3D OpenGL
Utility functions for OpenGL operations, shaders, and rendering
"""

import numpy as np
from typing import Optional, Tuple, List
from OpenGL.GL import *
from OpenGL.GLU import *
import math


def check_gl_error(operation: str = "") -> bool:
    """
    Check for OpenGL errors and print them
    
    Args:
        operation: Description of operation being performed
        
    Returns:
        True if error found, False otherwise
    """
    error = glGetError()
    if error != GL_NO_ERROR:
        error_msg = gluErrorString(error)
        print(f"OpenGL Error {operation}: {error_msg} (0x{error:04x})")
        return True
    return False


def setup_opengl_state() -> None:
    """Setup basic OpenGL state for 3D rendering"""
    # Enable depth testing
    glEnable(GL_DEPTH_TEST)
    glDepthFunc(GL_LESS)
    
    # Enable back-face culling
    glEnable(GL_CULL_FACE)
    glCullFace(GL_BACK)
    glFrontFace(GL_CCW)
    
    # Enable blending for transparency
    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
    
    # Enable smooth shading
    glShadeModel(GL_SMOOTH)
    
    # Enable color material
    glEnable(GL_COLOR_MATERIAL)
    glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)
    
    # Set up basic lighting
    glEnable(GL_LIGHTING)
    glEnable(GL_LIGHT0)
    
    # Enable normalize for scaled objects
    glEnable(GL_NORMALIZE)


def cleanup_opengl_state() -> None:
    """Cleanup OpenGL state"""
    # Disable all enabled states
    glDisable(GL_DEPTH_TEST)
    glDisable(GL_CULL_FACE)
    glDisable(GL_BLEND)
    glDisable(GL_LIGHTING)
    glDisable(GL_LIGHT0)
    glDisable(GL_COLOR_MATERIAL)
    glDisable(GL_NORMALIZE)


def create_shader_program(vertex_source: str, fragment_source: str) -> Optional[int]:
    """
    Create shader program from source code
    
    Args:
        vertex_source: Vertex shader source code
        fragment_source: Fragment shader source code
        
    Returns:
        Shader program ID or None if failed
    """
    try:
        # Check if shaders are supported
        if not glCreateShader:
            print("Shaders not supported on this system")
            return None
            
        # Create vertex shader
        vertex_shader = glCreateShader(GL_VERTEX_SHADER)
        glShaderSource(vertex_shader, vertex_source)
        glCompileShader(vertex_shader)
        
        # Check vertex shader compilation
        if not glGetShaderiv(vertex_shader, GL_COMPILE_STATUS):
            error = glGetShaderInfoLog(vertex_shader)
            print(f"Vertex shader compilation failed: {error}")
            return None
        
        # Create fragment shader
        fragment_shader = glCreateShader(GL_FRAGMENT_SHADER)
        glShaderSource(fragment_shader, fragment_source)
        glCompileShader(fragment_shader)
        
        # Check fragment shader compilation
        if not glGetShaderiv(fragment_shader, GL_COMPILE_STATUS):
            error = glGetShaderInfoLog(fragment_shader)
            print(f"Fragment shader compilation failed: {error}")
            return None
        
        # Create program
        program = glCreateProgram()
        glAttachShader(program, vertex_shader)
        glAttachShader(program, fragment_shader)
        glLinkProgram(program)
        
        # Check program linking
        if not glGetProgramiv(program, GL_LINK_STATUS):
            error = glGetProgramInfoLog(program)
            print(f"Shader program linking failed: {error}")
            return None
        
        # Cleanup shaders (they're linked into the program now)
        glDeleteShader(vertex_shader)
        glDeleteShader(fragment_shader)
        
        return program
        
    except Exception as e:
        print(f"Error creating shader program: {e}")
        return None


def load_texture(image_data: np.ndarray, width: int, height: int) -> Optional[int]:
    """
    Load texture from image data
    
    Args:
        image_data: Image data as numpy array (RGB or RGBA)
        width: Image width
        height: Image height
        
    Returns:
        Texture ID or None if failed
    """
    try:
        # Generate texture
        texture_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture_id)
        
        # Set texture parameters
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        
        # Upload texture data
        if image_data.shape[2] == 3:  # RGB
            glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, width, height, 0, 
                        GL_RGB, GL_UNSIGNED_BYTE, image_data)
        elif image_data.shape[2] == 4:  # RGBA
            glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, 
                        GL_RGBA, GL_UNSIGNED_BYTE, image_data)
        
        glBindTexture(GL_TEXTURE_2D, 0)
        return texture_id
        
    except Exception as e:
        print(f"Error loading texture: {e}")
        return None


def render_quad(size: float = 1.0, texture_id: Optional[int] = None) -> None:
    """
    Render a quad (rectangle)
    
    Args:
        size: Size of the quad
        texture_id: Optional texture to apply
    """
    half_size = size / 2.0
    
    if texture_id:
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, texture_id)
    
    glBegin(GL_QUADS)
    glNormal3f(0, 0, 1)
    
    glTexCoord2f(0, 0)
    glVertex3f(-half_size, -half_size, 0)
    
    glTexCoord2f(1, 0)
    glVertex3f(half_size, -half_size, 0)
    
    glTexCoord2f(1, 1)
    glVertex3f(half_size, half_size, 0)
    
    glTexCoord2f(0, 1)
    glVertex3f(-half_size, half_size, 0)
    
    glEnd()
    
    if texture_id:
        glBindTexture(GL_TEXTURE_2D, 0)
        glDisable(GL_TEXTURE_2D)


def render_circle(radius: float = 1.0, segments: int = 32, filled: bool = True) -> None:
    """
    Render a circle
    
    Args:
        radius: Circle radius
        segments: Number of segments for smoothness
        filled: True for filled circle, False for outline
    """
    if filled:
        glBegin(GL_TRIANGLE_FAN)
        glVertex3f(0, 0, 0)  # Center
    else:
        glBegin(GL_LINE_LOOP)
    
    for i in range(segments):
        angle = 2.0 * math.pi * i / segments
        x = radius * math.cos(angle)
        y = radius * math.sin(angle)
        glVertex3f(x, y, 0)
    
    glEnd()


def render_cube(size: float = 1.0) -> None:
    """
    Render a cube
    
    Args:
        size: Size of the cube
    """
    half = size / 2.0
    
    glBegin(GL_QUADS)
    
    # Front face
    glNormal3f(0, 0, 1)
    glVertex3f(-half, -half, half)
    glVertex3f(half, -half, half)
    glVertex3f(half, half, half)
    glVertex3f(-half, half, half)
    
    # Back face
    glNormal3f(0, 0, -1)
    glVertex3f(-half, -half, -half)
    glVertex3f(-half, half, -half)
    glVertex3f(half, half, -half)
    glVertex3f(half, -half, -half)
    
    # Top face
    glNormal3f(0, 1, 0)
    glVertex3f(-half, half, -half)
    glVertex3f(-half, half, half)
    glVertex3f(half, half, half)
    glVertex3f(half, half, -half)
    
    # Bottom face
    glNormal3f(0, -1, 0)
    glVertex3f(-half, -half, -half)
    glVertex3f(half, -half, -half)
    glVertex3f(half, -half, half)
    glVertex3f(-half, -half, half)
    
    # Right face
    glNormal3f(1, 0, 0)
    glVertex3f(half, -half, -half)
    glVertex3f(half, half, -half)
    glVertex3f(half, half, half)
    glVertex3f(half, -half, half)
    
    # Left face
    glNormal3f(-1, 0, 0)
    glVertex3f(-half, -half, -half)
    glVertex3f(-half, -half, half)
    glVertex3f(-half, half, half)
    glVertex3f(-half, half, -half)
    
    glEnd()


def setup_perspective(fov: float, aspect: float, near: float, far: float) -> None:
    """
    Setup perspective projection
    
    Args:
        fov: Field of view in degrees
        aspect: Aspect ratio (width/height)
        near: Near clipping plane
        far: Far clipping plane
    """
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fov, aspect, near, far)
    glMatrixMode(GL_MODELVIEW)


def setup_orthographic(left: float, right: float, bottom: float, 
                      top: float, near: float, far: float) -> None:
    """
    Setup orthographic projection
    
    Args:
        left: Left clipping plane
        right: Right clipping plane
        bottom: Bottom clipping plane
        top: Top clipping plane
        near: Near clipping plane
        far: Far clipping plane
    """
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    glOrtho(left, right, bottom, top, near, far)
    glMatrixMode(GL_MODELVIEW)


def create_display_list(render_func) -> int:
    """
    Create OpenGL display list for optimized rendering
    
    Args:
        render_func: Function that contains rendering commands
        
    Returns:
        Display list ID
    """
    display_list = glGenLists(1)
    glNewList(display_list, GL_COMPILE)
    render_func()
    glEndList()
    return display_list


def delete_display_list(display_list_id: int) -> None:
    """
    Delete OpenGL display list
    
    Args:
        display_list_id: Display list to delete
    """
    glDeleteLists(display_list_id, 1)