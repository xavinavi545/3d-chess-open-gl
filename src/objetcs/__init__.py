"""
Objects module for Chess 3D OpenGL
3D objects, scenes, and rendering components
"""

# Base classes
from .base_group.base_group import BaseGroup
from .base_object.base_object import BaseObject

# Chess board components
from .chess_base.chess_base import ChessBase
from .chess_board.chess_board import ChessBoard, FIELD_NAME


# Chess pieces
from .pieces.piece import Piece, PieceOptions, PieceChessPosition
from .pieces.bishop import Bishop
from .pieces.king import King
from .pieces.knight import Knight
from .pieces.pawn import Pawn
from .pieces.queen import Queen
from .pieces.rook import Rook

__all__ = [
    # Base classes
    'BaseGroup', 'BaseObject',
    
    # Board components
    'ChessBase', 'ChessBoard', 'FIELD_NAME', 'ChessFieldType', 'DroppableField',
    
    # Pieces
    'Piece', 'PieceOptions', 'PieceChessPosition',
    'Bishop', 'King', 'Knight', 'Pawn', 'Queen', 'Rook',
]