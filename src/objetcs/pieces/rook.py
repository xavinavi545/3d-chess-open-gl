"""
Rook piece for Chess 3D OpenGL
"""

import os
from .piece import Piece, PieceOptions


class Rook(Piece):
    """
    Rook chess piece
    Equivalent to Rook.ts
    """
    
    def __init__(self, name: str, options: PieceOptions):
        """
        Initialize rook piece
        
        Args:
            name: Piece name
            options: Piece initialization options
        """
        # Construct path to Rook model
        rook_model = os.path.join("src", "assets", "Rook", "Rook.glb")
        
        # Initialize with rook model
        super().__init__(name, rook_model, options)