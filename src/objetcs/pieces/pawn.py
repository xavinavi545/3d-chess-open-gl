"""
Pawn piece for Chess 3D OpenGL
"""

import os
from .piece import Piece, PieceOptions


class Pawn(Piece):
    """
    Pawn chess piece
    Equivalent to Pawn.ts
    """
    
    def __init__(self, name: str, options: PieceOptions):
        """
        Initialize pawn piece
        
        Args:
            name: Piece name
            options: Piece initialization options
        """
        # Construct path to Pawn model
        pawn_model = os.path.join("src", "assets", "Pawn", "Pawn.glb")
        
        # Initialize with pawn model
        super().__init__(name, pawn_model, options)