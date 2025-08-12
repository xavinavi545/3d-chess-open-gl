"""
Type definitions for Pieces Container
"""

from typing import Dict, List, Any
import chess

# Type aliases for promotable pieces
PromotablePieces = chess.PieceType  # ROOK, KNIGHT, BISHOP, QUEEN

# Evitamos imports circulares usando Any en lugar de imports específicos
PieceType = Any  # Equivalente a la clase Piece

# PieceSet usando Any para evitar dependencias circulares
class PieceSet:
    """
    Container for all pieces of one color
    Equivalent to PieceSet interface in TypeScript
    """
    def __init__(self):
        self.p: List[PieceType] = []       # Pawns
        self.r: List[PieceType] = []       # Rooks  
        self.n: List[PieceType] = []       # Knights
        self.b: List[PieceType] = []       # Bishops
        self.q: List[PieceType] = []       # Queens
        self.k: List[PieceType] = []       # Kings

# Pieces type (equivalent to TypeScript Pieces type)
Pieces = Dict[chess.Color, PieceSet]

# Chess position type for piece locations
class ChessPosition:
    """Chess board position"""
    def __init__(self, row: int, column: int):
        self.row = row
        self.column = column
    
    def __eq__(self, other) -> bool:
        if not isinstance(other, ChessPosition):
            return False
        return self.row == other.row and self.column == other.column
    
    def __repr__(self) -> str:
        return f"ChessPosition(row={self.row}, column={self.column})"