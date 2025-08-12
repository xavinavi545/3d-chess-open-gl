from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, Any, List, Optional
import chess

# Chess board coordinate in row/column (0..7, 0..7)
@dataclass
class ChessPosition:
    row: int
    column: int

    def to_square(self) -> chess.Square:
        # chess uses file=a..h (0..7), rank=1..8 (0..7 in 0-index)
        return chess.square(self.column, self.row)

    @staticmethod
    def from_square(sq: chess.Square) -> "ChessPosition":
        return ChessPosition(row=chess.square_rank(sq), column=chess.square_file(sq))

# Result types surfaced to the scene/UI
@dataclass
class ActionResult:
    removed_pieces_ids: List[int]
    promoted_piece: Optional[Any]  # promoted piece object (engine-specific), or None

@dataclass
class MoveResult:
    move: chess.Move
    removed_pieces_ids: List[int]
    promoted_piece: Optional[Any]
    stop_ai: bool

@dataclass
class PromotionResult:
    removed_piece_id: int
    promoted_piece: Any

@dataclass
class PromotionPayload:
    color: chess.Color
    dropped_field: Dict[str, Any]
    piece: Any
    promoted_piece_key: int  # e.g., chess.QUEEN
    move: chess.Move

# Callbacks
AiMoveCallback = Callable[[ActionResult], None]
OnEndGame      = Callable[[chess.Board, chess.Color], None]
OnPromotion    = Callable[[PromotionResult], None]
