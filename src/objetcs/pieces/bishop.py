"""
Bishop piece for Chess 3D OpenGL
"""

import os
from .piece import Piece, PieceOptions


class Bishop(Piece):
    """
    Bishop chess piece
    Equivalent to Bishop.ts
    """
    
    def __init__(self, name: str, options: PieceOptions):
        """
        Initialize bishop piece
        
        Args:
            name: Piece name
            options: Piece initialization options
        """
        # Construct path to Bishop model
        bishop_model = os.path.join("src", "assets", "Bishop", "Bishop.glb")
        
        # Initialize with bishop model
        super().__init__(name, bishop_model, options)