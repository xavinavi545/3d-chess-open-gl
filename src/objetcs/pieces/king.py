"""
King piece for Chess 3D OpenGL
"""

import os
from .piece import Piece, PieceOptions


class King(Piece):
    """
    King chess piece
    Equivalent to King.ts
    """
    
    def __init__(self, name: str, options: PieceOptions):
        """
        Initialize king piece
        
        Args:
            name: Piece name
            options: Piece initialization options
        """
        # Construct path to King model
        king_model = os.path.join("src", "assets", "King", "King.glb")
        
        # Initialize with king model
        super().__init__(name, king_model, options)