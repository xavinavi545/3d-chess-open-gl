"""
Queen piece for Chess 3D OpenGL
"""

import os
from .piece import Piece, PieceOptions


class Queen(Piece):
    """
    Queen chess piece
    Equivalent to Queen.ts
    """
    
    def __init__(self, name: str, options: PieceOptions):
        """
        Initialize queen piece
        
        Args:
            name: Piece name
            options: Piece initialization options
        """
        # Construct path to Queen model
        queen_model = os.path.join("src", "assets", "Queen", "Queen.glb")
        
        # Initialize with queen model
        super().__init__(name, queen_model, options)