"""
Chess Base object for Chess 3D OpenGL
Equivalent to ChessBase.ts - represents the physical base of the chess board
"""

import os
from OpenGL.GL import *
from ..base_object.base_object import BaseObject


class ChessBase(BaseObject):
    """
    Chess board base object - ALIGNED with pieces coordinate system
    """
    
    def __init__(self, name: str):
        """Initialize chess base with model path"""
        chess_base_model = os.path.join("src", "assets", "ChessBase", "ChessBase.glb")
        super().__init__(name, chess_base_model)
        
        # FIXED: Align with pieces coordinate system (centered at 0,0,0)
        self.base_scale = (8.0, 1.0, 8.0)    # 8x8 board, normal height
        self.base_position = (0.0, -0.2, 0.0)  # Centered like pieces, below board
    
    def render_self(self) -> None:
        """Render the chess base with CORRECT alignment"""
        if not self.loaded or self.disposed:
            return
        
        glPushMatrix()
        
        # Position at same coordinate system as pieces
        glTranslatef(*self.base_position)
        glScalef(*self.base_scale)
        
        # Set wood-like brown color
        glColor3f(0.6, 0.4, 0.2)
        
        # Render the model
        super().render_self()
        
        glPopMatrix()