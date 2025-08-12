"""
Pieces Container module for Chess 3D OpenGL
Manages all chess pieces, their creation, movement, and lifecycle
"""

from .pieces_container import PiecesContainer
from .types import Pieces, PieceSet, PromotablePieces, ChessPosition

__all__ = ['PiecesContainer', 'Pieces', 'PieceSet', 'PromotablePieces', 'ChessPosition']