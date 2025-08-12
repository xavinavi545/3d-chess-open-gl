"""
Utils module for Chess 3D OpenGL
Utility functions for chess logic, coordinate conversion, and OpenGL helpers
"""

from .chess import (
    is_piece, is_promotion_result, get_chess_notation, 
    get_matrix_position, is_promotion_move, get_opposite_color,
    square_to_position, position_to_square, is_valid_position, get_piece_symbol
)
from .general import (
    convert_to_world_position, convert_to_local_position,
    center_middle, normalize_vector, distance_3d, clamp, lerp,
    degrees_to_radians, radians_to_degrees
)
from .opengl_helpers import (
    setup_opengl_state, cleanup_opengl_state, create_shader_program,
    load_texture, render_quad, render_circle, check_gl_error,
    render_cube, setup_perspective, setup_orthographic
)

__all__ = [
    # Chess utilities
    'is_piece', 'is_promotion_result', 'get_chess_notation', 
    'get_matrix_position', 'is_promotion_move', 'get_opposite_color',
    'square_to_position', 'position_to_square', 'is_valid_position', 'get_piece_symbol',
    
    # General utilities
    'convert_to_world_position', 'convert_to_local_position',
    'center_middle', 'normalize_vector', 'distance_3d', 'clamp', 'lerp',
    'degrees_to_radians', 'radians_to_degrees',
    
    # OpenGL utilities
    'setup_opengl_state', 'cleanup_opengl_state', 'create_shader_program',
    'load_texture', 'render_quad', 'render_circle', 'check_gl_error',
    'render_cube', 'setup_perspective', 'setup_orthographic',
]