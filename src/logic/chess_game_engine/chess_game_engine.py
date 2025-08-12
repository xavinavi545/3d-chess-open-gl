"""
ChessGameEngine (local, no worker)
- Integrates python-chess rules with your 3D scene
- White = human, Black = AI (configurable)
- Human promotions are handled via a scene callback (non-blocking)
"""

from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, List, Dict, Any, Tuple, Callable

import chess
import numpy as np

from ..game_interface.game_interface import GameInterface
from ..pieces_container.pieces_container import PiecesContainer
from ...objetcs.chess_board.chess_board import ChessBoard
from ...objetcs.pieces.piece import Piece
from ..chess_ai.chess_ai import ChessAi


# ---------------- result / callbacks ----------------

@dataclass
class ActionResult:
    removed_pieces_ids: List[int]
    captured_piece_type: Optional[int] = None
    captured_piece_color: Optional[chess.Color] = None
    promoted_piece: Optional[Piece] = None


OnEndGame = Callable[[str], None]
AiMoveCallback = Callable[[ActionResult], None]
OnPromotion = Callable[[Dict[str, Any]], None]  # {"color", "choices", "to_rc"}


# ---------------- engine ----------------

class ChessGameEngine:
    def __init__(self, world: Any, loader: Any):
        self.world = world
        self.loader = loader

        self.chess_board = ChessBoard("ChessBoard", loader)
        # Backward-compatible: your container likely takes (board, loader)
        self.pieces_container = PiecesContainer(self.chess_board, loader)

        self.chess_game = chess.Board()
        self.game_interface = GameInterface()

        # selection / dragging
        self.selected: Optional[Piece] = None
        self._selected_from_rc: Optional[Tuple[int, int]] = None
        self._selected_initial_world: Optional[np.ndarray] = None
        self._drag_lift = 0.30  # how high we lift while dragging

        # callbacks
        self.on_end_game_callback: Optional[OnEndGame] = None
        self.on_promotion_callback: Optional[OnPromotion] = None
        self.ai_move_callback: Optional[AiMoveCallback] = None

        # AI
        self.ai = ChessAi()
        self._ai_enabled: bool = True
        self._ai_side: chess.Color = chess.BLACK
        self._ai_pending: bool = False

        # pending human promotion payload
        self._pending_promo: Optional[Dict[str, Any]] = None

    # ---------------- lifecycle ----------------

    def init(self) -> None:
        body = self.chess_board.init()
        try:
            if hasattr(self.world, "add_body"):
                self.world.add_body(body)
        except Exception:
            pass
        # IMPORTANT: pass board explicitly to the container
        self.pieces_container.init_pieces(self.chess_board)

    def start(
        self,
        ai_move_callback: AiMoveCallback,
        on_end_game: OnEndGame,
        on_promotion: OnPromotion
    ) -> chess.Color:
        self.on_end_game_callback = on_end_game
        self.on_promotion_callback = on_promotion
        self.ai_move_callback = ai_move_callback

        self.game_interface.init(chess.WHITE)  # human plays white

        if self._ai_enabled:
            self.ai.init(self._ai_side, self.chess_game.fen())

        print("Haz click en una pieza blanca para empezar")
        return chess.WHITE

    def update(self) -> None:
        self.chess_board.update()
        self.pieces_container.update()

        if self._ai_enabled and self._ai_pending and self.chess_game.turn == self._ai_side:
            self._ai_pending = False
            self._do_ai_move()

        if self.chess_game.is_game_over():
            result = self.chess_game.result()
            if self.on_end_game_callback:
                self.on_end_game_callback(result)

    def cleanup(self) -> None:
        try:
            if hasattr(self.world, "remove_body") and hasattr(self.chess_board, "physics_body"):
                self.world.remove_body(self.chess_board.physics_body)
        except Exception:
            pass
        self.pieces_container.cleanup()
        try:
            self.game_interface.cleanup()
        except Exception:
            pass

    # ---------------- queries/helpers ----------------

    def is_any_selected(self) -> bool:
        return self.selected is not None

    def get_all_pieces(self) -> List[Piece]:
        return self.pieces_container.get_all_pieces()

    def get_piece_at(self, row: int, col: int) -> Optional[Piece]:
        return self.pieces_container.get_piece_at(row, col)

    @staticmethod
    def _rc_to_square(row: int, col: int) -> chess.Square:
        # row -> rank, col -> file
        return chess.square(col, row)

    @staticmethod
    def _square_to_rc(sq: chess.Square) -> Tuple[int, int]:
        return chess.square_rank(sq), chess.square_file(sq)

    @staticmethod
    def _is_piece_white(piece: Any) -> bool:
        """Robustly decide if a piece belongs to White for selection gating."""
        col = getattr(piece, "color", True)
        # python-chess uses True for white
        if isinstance(col, bool):
            return col
        # your PieceColor enum exposes .is_white property
        iw = getattr(col, "is_white", None)
        if isinstance(iw, bool):
            return iw
        # fallback: treat any non-False as white
        return True

    # ---------------- selection/dragging ----------------

    def select(self, piece: Piece) -> None:
        # only human side (white) and only when it's White's turn
        if not self._is_piece_white(piece):
            return
        if self.chess_game.turn != chess.WHITE:
            return

        self.selected = piece
        self._selected_from_rc = (piece.chess_position.row, piece.chess_position.column)

        pos = getattr(piece, "position", None)
        if pos is None and hasattr(piece, "get_world_position"):
            pos = piece.get_world_position()
        if pos is None:
            pos = [0.0, 0.8, 0.0]
        self._selected_initial_world = np.array(pos, dtype=float)

        # highlight legal target squares
        self.chess_board.clear_marked_planes()
        src_sq = self._rc_to_square(*self._selected_from_rc)
        for mv in self.chess_game.legal_moves:
            if mv.from_square == src_sq:
                r, c = self._square_to_rc(mv.to_square)
                self.chess_board.mark_plane_as_droppable(r, c)

    def move_selected_piece(self, x: float, z: float) -> None:
        if not self.selected:
            return
        y = self.chess_board.board_elevation + self._drag_lift
        self.selected.change_world_position(x, y, z)

    def deselect(self, field) -> Optional[ActionResult]:
        """Try to drop the selected piece onto a board field."""
        if not self.selected or self._selected_from_rc is None:
            return None

        # resolve target rc from field/user_data
        tr = tc = None
        if isinstance(field, dict):
            ud = field.get("user_data", {})
            cp = ud.get("chess_position") or field.get("chess_position")
            if cp:
                tr, tc = int(cp["row"]), int(cp["column"])

        if tr is None or tc is None:
            self._reset_selected_piece_position()
            self._clear_selection()
            self.chess_board.clear_marked_planes()
            return None

        fr, fc = self._selected_from_rc
        src = self._rc_to_square(fr, fc)
        dst = self._rc_to_square(tr, tc)
        move = chess.Move(src, dst)

        # Promotion? (must decide before push)
        src_pc = self.chess_game.piece_at(src)
        needs_promo = src_pc and src_pc.piece_type == chess.PAWN and chess.square_rank(dst) in (0, 7)
        if needs_promo:
            self._pending_promo = {"fr": fr, "fc": fc, "tr": tr, "tc": tc, "color": src_pc.color}
            self.chess_board.clear_marked_planes()
            self._clear_selection()
            if self.on_promotion_callback:
                self.on_promotion_callback({
                    "color": src_pc.color,
                    "choices": [chess.QUEEN, chess.ROOK, chess.BISHOP, chess.KNIGHT],
                    "to_rc": (tr, tc),
                })
            return None

        # Must be legal
        if move not in self.chess_game.legal_moves:
            self._reset_selected_piece_position()
            self._clear_selection()
            self.chess_board.clear_marked_planes()
            return None

        # capture info BEFORE push
        removed_ids: List[int] = []
        captured_type: Optional[int] = None
        captured_color: Optional[chess.Color] = None

        if self.chess_game.is_en_passant(move):
            cap_sq = chess.square(chess.square_file(dst), chess.square_rank(src))
            cap_pc = self.chess_game.piece_at(cap_sq)
            if cap_pc:
                captured_type, captured_color = cap_pc.piece_type, cap_pc.color
            cr, cc = self._square_to_rc(cap_sq)
            victim = self.pieces_container.get_piece_at(cr, cc)
        else:
            cap_pc = self.chess_game.piece_at(dst)
            if cap_pc:
                captured_type, captured_color = cap_pc.piece_type, cap_pc.color
            victim = self.pieces_container.get_piece_at(tr, tc)

        if victim:
            removed_ids.append(self.pieces_container.capture_piece(victim))

        # push to engine
        self.chess_game.push(move)

        # Castling rook animation (check before/with the same move)
        if self.chess_game.is_castling(move):
            if chess.square_file(dst) == 6:   # king-side
                rook_from = chess.square(7, chess.square_rank(dst))
                rook_to   = chess.square(5, chess.square_rank(dst))
            else:                              # queen-side
                rook_from = chess.square(0, chess.square_rank(dst))
                rook_to   = chess.square(3, chess.square_rank(dst))
            rfr, rfc = self._square_to_rc(rook_from)
            rtr, rtc = self._square_to_rc(rook_to)
            rook = self.pieces_container.get_piece_at(rfr, rfc)
            if rook:
                self.pieces_container.move_piece_to(rook, rtr, rtc)

        # move model
        self.pieces_container.move_piece_to(self.selected, tr, tc)

        self.chess_board.clear_marked_planes()
        self._clear_selection()
        self._queue_ai_move()

        return ActionResult(
            removed_pieces_ids=removed_ids,
            captured_piece_type=captured_type,
            captured_piece_color=captured_color
        )

    def confirm_promotion(self, piece_type: int) -> Optional[ActionResult]:
        """Scene calls this after human picks a promotion target."""
        if not self._pending_promo:
            return None

        fr = self._pending_promo["fr"]; fc = self._pending_promo["fc"]
        tr = self._pending_promo["tr"]; tc = self._pending_promo["tc"]

        src = self._rc_to_square(fr, fc)
        dst = self._rc_to_square(tr, tc)
        promo_move = chess.Move(src, dst, promotion=piece_type)

        if promo_move not in self.chess_game.legal_moves:
            self._pending_promo = None
            return None

        removed_ids: List[int] = []
        captured_type: Optional[int] = None
        captured_color: Optional[chess.Color] = None

        cap_pc = self.chess_game.piece_at(dst)
        if cap_pc:
            captured_type, captured_color = cap_pc.piece_type, cap_pc.color

        victim = self.pieces_container.get_piece_at(tr, tc)
        if victim:
            removed_ids.append(self.pieces_container.capture_piece(victim))

        self.chess_game.push(promo_move)

        mover = self.pieces_container.get_piece_at(fr, fc)
        if mover:
            self.pieces_container.move_piece_to(mover, tr, tc)
            try:
                self.pieces_container.promote_piece(mover, piece_type)
            except Exception:
                pass

        self._pending_promo = None
        self._queue_ai_move()

        return ActionResult(
            removed_pieces_ids=removed_ids,
            captured_piece_type=captured_type,
            captured_piece_color=captured_color
        )

    # ---------------- AI ----------------

    def _queue_ai_move(self) -> None:
        if self._ai_enabled and not self.chess_game.is_game_over():
            self._ai_pending = True

    def _do_ai_move(self) -> None:
        try:
            # sync AI board with current position
            self.ai.chess_game.set_fen(self.chess_game.fen())

            ai_move = self.ai.calc_ai_move()  # returns python-chess Move

            fr, fc = self._square_to_rc(ai_move.from_square)
            tr, tc = self._square_to_rc(ai_move.to_square)

            mover = self.pieces_container.get_piece_at(fr, fc)
            if mover is None:
                # keep engine running if model lookup fails
                self.chess_game.push(ai_move)
                return

            removed_ids: List[int] = []
            captured_type: Optional[int] = None
            captured_color: Optional[chess.Color] = None

            if self.chess_game.is_en_passant(ai_move):
                cap_sq = chess.square(chess.square_file(ai_move.to_square),
                                      chess.square_rank(ai_move.from_square))
                cap_pc = self.chess_game.piece_at(cap_sq)
            else:
                cap_pc = self.chess_game.piece_at(ai_move.to_square)

            if cap_pc:
                captured_type, captured_color = cap_pc.piece_type, cap_pc.color

            victim = self.pieces_container.get_piece_at(tr, tc)
            if victim:
                removed_ids.append(self.pieces_container.capture_piece(victim))

            self.chess_game.push(ai_move)
            self.pieces_container.move_piece_to(mover, tr, tc)

            # Castling visual for AI as well
            if self.chess_game.is_castling(ai_move):
                if chess.square_file(ai_move.to_square) == 6:
                    rook_from = chess.square(7, chess.square_rank(ai_move.to_square))
                    rook_to   = chess.square(5, chess.square_rank(ai_move.to_square))
                else:
                    rook_from = chess.square(0, chess.square_rank(ai_move.to_square))
                    rook_to   = chess.square(3, chess.square_rank(ai_move.to_square))
                rfr, rfc = self._square_to_rc(rook_from)
                rtr, rtc = self._square_to_rc(rook_to)
                rook = self.pieces_container.get_piece_at(rfr, rfc)
                if rook:
                    self.pieces_container.move_piece_to(rook, rtr, rtc)

            if ai_move.promotion:
                try:
                    self.pieces_container.promote_piece(mover, ai_move.promotion)
                except Exception:
                    pass

            if self.ai_move_callback:
                self.ai_move_callback(ActionResult(
                    removed_pieces_ids=removed_ids,
                    captured_piece_type=captured_type,
                    captured_piece_color=captured_color
                ))

        except Exception as e:
            print(f"AI move error: {e}")

    # ---------------- internals ----------------

    def _reset_selected_piece_position(self) -> None:
        if self.selected is None or self._selected_initial_world is None:
            return
        x, y, z = self._selected_initial_world.tolist()
        self.selected.change_world_position(x, y, z)

    def _clear_selection(self) -> None:
        self.selected = None
        self._selected_from_rc = None
        self._selected_initial_world = None
