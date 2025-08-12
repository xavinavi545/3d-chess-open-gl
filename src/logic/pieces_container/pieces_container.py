from __future__ import annotations
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple, Any

import chess

# Board
from ...objetcs.chess_board.chess_board import ChessBoard

# Piece base + options (use your existing definitions)
from ...objetcs.pieces.piece import Piece, PieceOptions, PieceChessPosition

# Concrete pieces
from ...objetcs.pieces.pawn import Pawn
from ...objetcs.pieces.rook import Rook
from ...objetcs.pieces.knight import Knight
from ...objetcs.pieces.bishop import Bishop
from ...objetcs.pieces.queen import Queen
from ...objetcs.pieces.king import King


class PiecesContainer:
    """
    Creates and manages all 32 piece models using your existing piece API:
      subclass __init__(name: str, options: PieceOptions)
      piece.init((x,y,z), loader)

    Public API used by engine/scene:
      - init_pieces(board: Optional[ChessBoard] = None)
      - get_all_pieces()
      - get_piece_at(row, col)
      - move_piece_to(piece, row, col)
      - capture_piece(piece) -> int
      - promote_piece(piece, piece_type)
      - update(), cleanup()
    """

    def __init__(self, board: ChessBoard, loader: Any) -> None:
        self.chess_board: ChessBoard = board
        self.loader = loader

        # Only real Piece instances live here
        self._pieces: List[Piece] = []
        self._grid: Dict[Tuple[int, int], Piece] = {}

        self._lift_y: float = 0.30  # piece sits above the board

        # Graveyards (off-board)
        self._gy_left_origin  = (-6.5, 0.0,  2.8)  # captured BLACK -> left
        self._gy_right_origin = ( 6.5, 0.0,  2.8)  # captured WHITE -> right
        self._gy_cell_dx = 0.9
        self._gy_cell_dz = 0.9
        self._gy_per_row = 6
        self._gy_left_count = 0
        self._gy_right_count = 0

    # ---------- lifecycle ----------

    def init_pieces(self, board: Optional[ChessBoard] = None) -> None:
        """
        Create and place all 32 pieces.

        Backward-compatible:
          - init_pieces(self.chess_board)
          - init_pieces()
        """
        if board is not None:
            self.chess_board = board
        if getattr(self, "chess_board", None) is None:
            raise RuntimeError("PiecesContainer.init_pieces: chess_board is required")

        self._pieces.clear()
        self._grid.clear()
        self._gy_left_count = 0
        self._gy_right_count = 0

        # --- White ---
        for c in range(8):
            self._spawn_piece(Pawn,  f"Pawn{c}White",   chess.WHITE, 1, c)

        self._spawn_piece(Rook,   "Rook0White",   chess.WHITE, 0, 0)
        self._spawn_piece(Knight, "Knight1White", chess.WHITE, 0, 1)
        self._spawn_piece(Bishop, "Bishop2White", chess.WHITE, 0, 2)
        self._spawn_piece(Queen,  "Queen3White",  chess.WHITE, 0, 3)
        self._spawn_piece(King,   "King4White",   chess.WHITE, 0, 4)
        self._spawn_piece(Bishop, "Bishop5White", chess.WHITE, 0, 5)
        self._spawn_piece(Knight, "Knight6White", chess.WHITE, 0, 6)
        self._spawn_piece(Rook,   "Rook7White",   chess.WHITE, 0, 7)

        # --- Black ---
        for c in range(8):
            self._spawn_piece(Pawn,  f"Pawn{c}Black",   chess.BLACK, 6, c)

        self._spawn_piece(Rook,   "Rook0Black",   chess.BLACK, 7, 0)
        self._spawn_piece(Knight, "Knight1Black", chess.BLACK, 7, 1)
        self._spawn_piece(Bishop, "Bishop2Black", chess.BLACK, 7, 2)
        self._spawn_piece(Queen,  "Queen3Black",  chess.BLACK, 7, 3)
        self._spawn_piece(King,   "King4Black",   chess.BLACK, 7, 4)
        self._spawn_piece(Bishop, "Bishop5Black", chess.BLACK, 7, 5)
        self._spawn_piece(Knight, "Knight6Black", chess.BLACK, 7, 6)
        self._spawn_piece(Rook,   "Rook7Black",   chess.BLACK, 7, 7)

        print("✅ Successfully initialized 32 pieces")

    # ---------- queries ----------

    def get_all_pieces(self) -> List[Piece]:
        return list(self._pieces)

    def get_piece_at(self, row: int, col: int) -> Optional[Piece]:
        return self._grid.get((row, col))

    # ---------- actions ----------

    def move_piece_to(self, piece: Piece, row: int, col: int) -> None:
        # Guard
        if not isinstance(piece, Piece):
            print(f"⚠️ PiecesContainer.move_piece_to: got {type(piece)}; ignoring move to ({row},{col}).")
            return

        old = getattr(piece, "chess_position", None)
        if isinstance(old, PieceChessPosition):
            self._grid.pop((old.row, old.column), None)

        x, y0, z = self._rc_to_world(row, col)
        piece.change_world_position(x, y0 + self._lift_y, z)

        cp = PieceChessPosition(row=row, column=col)
        setattr(piece, "chess_position", cp)

        # guarded write — prevents crashes if something non-Piece slipped in
        if isinstance(piece, Piece):
            setattr(piece, "initial_chess_position", cp)

        setattr(piece, "on_board", True)
        setattr(piece, "pickable", True)
        self._grid[(row, col)] = piece

    def capture_piece(self, piece: Piece) -> int:
        if not isinstance(piece, Piece):
            return -1

        is_white = bool(getattr(piece, "color", True))
        gx, gy, gz = self._graveyard_slot("right" if is_white else "left")
        piece.change_world_position(gx, gy, gz)
        setattr(piece, "on_board", False)
        setattr(piece, "pickable", False)
        pos = getattr(piece, "chess_position", None)
        if isinstance(pos, PieceChessPosition):
            self._grid.pop((pos.row, pos.column), None)
            pos.row = -1
            pos.column = -1
        return getattr(piece, "id", -1)

    def promote_piece(self, piece: Piece, piece_type: int) -> None:
        if not isinstance(piece, Piece):
            return
        try:
            if hasattr(piece, "replace_with"):
                mapping = {chess.QUEEN: Queen, chess.ROOK: Rook, chess.BISHOP: Bishop, chess.KNIGHT: Knight}
                cls = mapping.get(piece_type)
                if not cls:
                    return
                is_white = bool(getattr(piece, "color", True))
                pos = getattr(piece, "chess_position", None)
                if not isinstance(pos, PieceChessPosition):
                    return
                r, c = pos.row, pos.column

                # Build new piece with the SAME API (name, options)
                opts = PieceOptions(
                    color=is_white,
                    initial_chess_position=PieceChessPosition(row=r, column=c)
                )
                newp = cls(f"Promo{cls.__name__}", opts)
                if not isinstance(newp, Piece):
                    return

                x, y0, z = self._rc_to_world(r, c)
                newp.init((x, y0 + self._lift_y, z), self.loader)
                setattr(newp, "on_board", True)
                setattr(newp, "pickable", True)
                setattr(newp, "initial_chess_position", opts.initial_chess_position)

                piece.replace_with(newp)

                # swap in our list (best effort)
                try:
                    idx = self._pieces.index(piece)
                    self._pieces[idx] = newp
                except ValueError:
                    self._pieces.append(newp)
        except Exception:
            pass  # never crash engine on promotion visuals

    def update(self) -> None:
        pass

    def cleanup(self) -> None:
        self._pieces.clear()
        self._grid.clear()
        self._gy_left_count = 0
        self._gy_right_count = 0

    # ---------- internals ----------

    def _spawn_piece(self, cls, name: str, color: chess.Color, row: int, col: int) -> Piece:
        """
        Construct the piece with your existing API:
          cls(name, PieceOptions(...))
        then place + index it and call piece.init(world_pos, loader).
        """
        opts = PieceOptions(
            color=bool(color),
            initial_chess_position=PieceChessPosition(row=row, column=col)
        )
        p = cls(name, opts)
        if not isinstance(p, Piece):
            raise TypeError(f"{cls.__name__} ctor did not return a Piece (got {type(p)})")

        # world placement + model load
        x, y0, z = self._rc_to_world(row, col)
        p.init((x, y0 + self._lift_y, z), self.loader)

        # logical/index
        setattr(p, "chess_position", opts.initial_chess_position)
        setattr(p, "initial_chess_position", opts.initial_chess_position)  # guarded path unnecessary here
        setattr(p, "on_board", True)
        setattr(p, "pickable", True)

        self._pieces.append(p)
        self._grid[(row, col)] = p
        return p

    def _rc_to_world(self, row: int, col: int) -> Tuple[float, float, float]:
        x, y0, z = self.chess_board.rc_to_world(row, col)
        dx = getattr(self.chess_board, "piece_align_dx", 0.0)
        dz = getattr(self.chess_board, "piece_align_dz", 0.0)
        return (x + dx, y0, z + dz)

    def _graveyard_slot(self, side: str) -> Tuple[float, float, float]:
        y0 = float(getattr(self.chess_board, "board_elevation", 0.0))
        if side == "left":
            idx = self._gy_left_count
            ox, _, oz = self._gy_left_origin
            self._gy_left_count += 1
        else:
            idx = self._gy_right_count
            ox, _, oz = self._gy_right_origin
            self._gy_right_count += 1
        row = idx // self._gy_per_row
        col = idx %  self._gy_per_row
        x = ox + col * self._gy_cell_dx
        z = oz - row * self._gy_cell_dz
        return (x, y0 + self._lift_y, z)
