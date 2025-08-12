"""
Knight piece for Chess 3D OpenGL
"""

import os
import math
from .piece import Piece, PieceOptions


class Knight(Piece):
    """
    Knight chess piece
    Equivalent to Knight.ts
    """
    
    def __init__(self, name: str, options: PieceOptions):
        """
        Initialize knight piece
        
        Args:
            name: Piece name
            options: Piece initialization options
        """
        # Construct path to Knight model
        knight_model = os.path.join("src", "assets", "Knight", "Knight.glb")
        
        # Initialize with knight model
        super().__init__(name, knight_model, options)
        
        # Apply special rotation for black knights (equivalent to quaternion.set())
        if self.color == False:  # False = BLACK in python-chess
            self.set_rotation(0, math.pi, 0)