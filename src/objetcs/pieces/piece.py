# src/objetcs/pieces/piece.py
"""
Base Piece class for Chess 3D OpenGL
Abstract base class for all chess pieces
"""

from dataclasses import dataclass
from typing import Optional, Tuple, Dict, Any
import numpy as np
import chess
from OpenGL.GL import *

from ..base_object.base_object import BaseObject
from ...constants.colors import BLACK_COLOR_PIECE, WHITE_COLOR_PIECE
from ...logic.loading_manager.loading_manager import CustomLoadingManager


@dataclass
class PieceChessPosition:
    row: int
    column: int

    def __eq__(self, other) -> bool:
        return isinstance(other, PieceChessPosition) and \
               self.row == other.row and self.column == other.column

    def __repr__(self) -> str:
        return f"PieceChessPosition(row={self.row}, column={self.column})"


@dataclass
class PieceOptions:
    initial_chess_position: PieceChessPosition
    color: chess.Color


class Piece(BaseObject):
    """
    Abstract base class for chess pieces.
    Physics Y == visual/world Y (no height offsets anywhere).
    """

    def __init__(self, name: str, model_path: Optional[str], options: PieceOptions):
        super().__init__(name, model_path)

        # Options
        self._chess_position = options.initial_chess_position
        self._color = options.color

        # “Physics” (lightweight placeholder)
        self.initial_mass = 0.1
        self.current_mass = self.initial_mass
        self.size = np.array([0.3, 0.5, 0.3], dtype=np.float32)

        self.physics_body: Optional[Dict[str, Any]] = None

        # Render/material
        self.material_color = WHITE_COLOR_PIECE if self._color == chess.WHITE else BLACK_COLOR_PIECE

        # State
        self.has_moved = False
        self.is_captured = False

        # ID
        self.piece_id = id(self)

        # Optional: a function we can set to convert (row,col)->world
        # e.g. piece.rc_to_world_fn = chess_board.rc_to_world
        self.rc_to_world_fn = None

    # ---------- lifecycle ----------

    def init(self, initial_position: Tuple[float, float, float],
             loader: CustomLoadingManager) -> Dict[str, Any]:
        """Load model + create pseudo-physics and set initial transform."""
        self.init_model(loader)
        self._change_material()
        self._create_physics_body(initial_position)

        # Visual transform
        self.set_position(*initial_position)
        self.set_scale(15.0, 15.0, 15.0)
        return self.physics_body

    def _change_material(self) -> None:
        self.material_color = WHITE_COLOR_PIECE if self._color == chess.WHITE else BLACK_COLOR_PIECE
        self.cast_shadow = True
        self.receive_shadow = True

    def _create_physics_body(self, initial_position: Tuple[float, float, float]) -> None:
        """Physics position == world position (no Y offset)."""
        self.physics_body = {
            "mass": self.initial_mass,
            "position": np.array(initial_position, dtype=np.float32).copy(),
            "size": self.size.copy(),
            "sleep_speed_limit": 0.5,
            "velocity": np.array([0.0, 0.0, 0.0], dtype=np.float32),
            "angular_velocity": np.array([0.0, 0.0, 0.0], dtype=np.float32),
        }

    # ---------- properties ----------

    @property
    def chess_position(self) -> PieceChessPosition:
        return self._chess_position

    @chess_position.setter
    def chess_position(self, value: PieceChessPosition):
        self._chess_position = value

    @property
    def color(self) -> chess.Color:
        return self._color

    @property
    def id(self) -> int:
        return self.piece_id

    # ---------- movement API ----------

    def change_position(
        self,
        chess_position: PieceChessPosition,
        world_position: Optional[Tuple[float, float, float]] = None,
        use_height_offset: bool = False,  # kept for API compatibility, ignored
        animate: bool = False,            # kept for API compatibility, ignored
    ) -> None:
        """
        Update both the logical chess coordinates and the world transform.
        If world_position is None, tries to use rc_to_world_fn.
        """
        self._chess_position = chess_position

        if world_position is None and self.rc_to_world_fn:
            x, y0, z = self.rc_to_world_fn(chess_position.row, chess_position.column)
            world_position = (x, y0 + 0.30, z)

        if world_position is not None:
            self.change_world_position(*world_position)
            self.has_moved = True

    def change_world_position(
        self,
        x: float,
        y: float,
        z: float,
        use_height_offset: bool = False  # accepted but ignored
    ) -> None:
        """Physics Y == visual Y."""
        if self.physics_body:
            self.physics_body["position"][0] = float(x)
            self.physics_body["position"][1] = float(y)
            self.physics_body["position"][2] = float(z)

        self.set_position(float(x), float(y), float(z))

    def remove_mass(self) -> None:
        if self.physics_body:
            self.physics_body["mass"] = 0.0
        self.current_mass = 0.0

    def reset_mass(self) -> None:
        if self.physics_body:
            self.physics_body["mass"] = self.initial_mass
        self.current_mass = self.initial_mass

    def apply_force(self, force: Tuple[float, float, float]) -> None:
        if self.physics_body:
            for i in range(3):
                self.physics_body["velocity"][i] += force[i]

    # ---------- ticking & render ----------

    def update(self) -> None:
        """Keep the visual transform in sync with the 'physics' transform."""
        if self.physics_body and not self.disposed:
            body_pos = self.physics_body["position"]
            # No height math here: physics Y is already the visual Y
            self.set_position(body_pos[0], body_pos[1], body_pos[2])

            # Tiny damping to calm dragging
            d = 0.98
            self.physics_body["velocity"] *= d
            self.physics_body["angular_velocity"] *= d

    def render_self(self) -> None:
        if not self.loaded or self.disposed or self.is_captured:
            return

        glPushMatrix()
        glColor3f(*(WHITE_COLOR_PIECE if self._color == chess.WHITE else BLACK_COLOR_PIECE))
        glScalef(0.8, 0.8, 0.8)
        super().render_self()
        glPopMatrix()

    def dispose(self) -> None:
        if self.disposed:
            return
        self.is_captured = True
        self.physics_body = None
        super().dispose()

try:
    Piece  # ensure the base class is already defined in this module
except NameError:
    pass
else:
    def _get_initial_chess_position(self):
        # Prefer the live logical position if available
        return getattr(self, "chess_position", getattr(self, "_initial_chess_position", None))

    def _set_initial_chess_position(self, v):
        # Keep a private backup
        setattr(self, "_initial_chess_position", v)
        # If the class exposes .chess_position, keep it in sync too
        try:
            setattr(self, "chess_position", v)
        except Exception:
            pass

    # Install the property on the class
    if not hasattr(Piece, "initial_chess_position"):
        Piece.initial_chess_position = property(_get_initial_chess_position, _set_initial_chess_position)