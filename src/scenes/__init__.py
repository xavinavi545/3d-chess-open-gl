"""
Scenes module for Chess 3D OpenGL
3D scene management and rendering
"""

from .basic_scene.basic_scene import BasicScene, BasicSceneOptions, BasicSceneProps, LightOptions
from .chess_scene.chess_scene import ChessScene

__all__ = ['BasicScene', 'BasicSceneOptions', 'BasicSceneProps', 'LightOptions', 'ChessScene']