from __future__ import annotations
from enum import Enum
from typing import Dict, List, Union, Literal, Tuple

# ---- Piece & board typing used by AI/eval tables ----
PieceType = Literal['p', 'n', 'b', 'r', 'q', 'k']
SquareTableKeys = Union[PieceType, Literal['k_endGame']]

PieceSet = Dict[PieceType, Union[int, str, List]]
PieceWeights = Dict[SquareTableKeys, int]
PieceSquareTables = Dict[SquareTableKeys, List[List[int]]]

# OpenGL color tuples
ColorTuple = Tuple[float, float, float]
ColorTupleRGBA = Tuple[float, float, float, float]

# ---- Added back: PieceColor used by the 3D pieces / container ----
class PieceColor(Enum):
    WHITE = 1
    BLACK = 2

    @property
    def is_white(self) -> bool:
        return self is PieceColor.WHITE

    @property
    def is_black(self) -> bool:
        return self is PieceColor.BLACK

# Optional helpers if you ever convert to/from python-chess booleans
def piececolor_from_bool(chess_white: bool) -> PieceColor:
    """True -> WHITE, False -> BLACK (python-chess convention)."""
    return PieceColor.WHITE if chess_white else PieceColor.BLACK

def piececolor_to_bool(color: PieceColor) -> bool:
    """WHITE -> True, BLACK -> False."""
    return color is PieceColor.WHITE
