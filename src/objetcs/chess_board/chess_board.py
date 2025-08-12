"""
Chess Board for Chess 3D OpenGL - ACTUALIZADO
Complete chess board implementation with field matrix, drop zones, and base
Equivalent to ChessBoard.ts but adapted for Python/OpenGL
TYPES INTEGRADOS desde types.py
"""

import math
from typing import List, Optional, Dict, Any, Tuple
from enum import Enum
from dataclasses import dataclass
import numpy as np
from OpenGL.GL import *

from ..base_group.base_group import BaseGroup
from ..chess_base.chess_base import ChessBase
from ...constants.colors import BLACK_COLOR_FIELD, WHITE_COLOR_FIELD
from ...logic.loading_manager.loading_manager import CustomLoadingManager
from ...utils.general import center_middle

# ---------- Board <-> World mapping (single source of truth) ----------
CELL_SIZE = 1.0
HALF = 3.5             # (8 - 1) / 2
BOARD_OFFSET_X = 0.0   # adjust only if the .glb base needs a tiny nudge
BOARD_OFFSET_Z = 0.0
SURFACE_Y = 0.0        # plane Y where squares lie
# ----------------------------------------------------------------------


# Types integrados (anteriormente en types.py)
class ChessFieldType(Enum):
    """Chess field color type"""
    BLACK = 0
    WHITE = 1


@dataclass
class DroppableField:
    """Droppable field data structure"""
    plane_id: int   # ID del campo
    circle_id: int  # ID del círculo indicador


@dataclass
class ChessPosition:
    """Chess position on the board"""
    row: int
    column: int

    def __eq__(self, other) -> bool:
        if not isinstance(other, ChessPosition):
            return False
        return self.row == other.row and self.column == other.column

    def __repr__(self) -> str:
        return f"ChessPosition(row={self.row}, column={self.column})"


# Type alias for object ID
Id = int

# Constants
FIELD_NAME = "Field"


class ChessBoard(BaseGroup):
    """
    Chess board with complete functionality
    Equivalent to ChessBoard.ts with full feature parity
    MEJORADO con mejor renderizado y validación
    """

    def __init__(self, name: str, loader: CustomLoadingManager):
        """
        Initialize chess board

        Args:
            name: Board name
            loader: Loading manager for assets
        """
        super().__init__(name)

        self.size = 8
        self.loader = loader

        # Chess base (the physical base under the board)
        self.chess_base = ChessBase("ChessBase")

        # Board matrix to track field IDs (equivalent to boardMatrix)
        self.board_matrix: List[List[Id]] = []

        # Currently droppable fields (equivalent to currentlyDroppable)
        self.currently_droppable: List[DroppableField] = []

        # Field storage (equivalent to Three.js object hierarchy)
        self.fields: Dict[Id, Dict[str, Any]] = {}
        self.drop_circles: Dict[Id, Dict[str, Any]] = {}

        # ID counters
        self._field_id_counter = 0
        self._circle_id_counter = 10000  # Start circles at different range

        # Physics body placeholder (equivalent to Cannon.js Body)
        self.physics_body: Optional[Dict[str, Any]] = None

        # Rendering improvements
        self.field_thickness = 0.02  # Espesor de los campos
        self.board_elevation = SURFACE_Y  # keep board aligned to plane

        # Visual settings
        self.show_coordinates = True
        self.show_border = True
        self.border_width = 0.1

        # ---- Fine alignment shim for piece pivots (tiny global nudge) ----
        # If pieces look slightly shifted left/right or front/back, tweak these.
        self.piece_align_dx = -0.50   # left(-)/right(+)
        self.piece_align_dz = -0.50   # back(-)/front(+)

    # --------- ID helpers ---------
    def _get_next_field_id(self) -> Id:
        """Generate next field ID"""
        self._field_id_counter += 1
        return self._field_id_counter

    def _get_next_circle_id(self) -> Id:
        """Generate next circle ID"""
        self._circle_id_counter += 1
        return self._circle_id_counter
    # ------------------------------

    # ---------- Mapping helpers (used by board, pieces, picking) ----------
    def rc_to_world(self, row: int, col: int) -> Tuple[float, float, float]:
        """Center of (row, col) in world coords."""
        x = (col - HALF) * CELL_SIZE + BOARD_OFFSET_X
        z = (row - HALF) * CELL_SIZE + BOARD_OFFSET_Z
        return float(x), float(self.board_elevation), float(z)

    def rc_to_world_piece(self, row: int, col: int) -> Tuple[float, float, float]:
        """
        Piece-aligned mapping: same as rc_to_world but with a tiny
        corrective offset so GLB pivots land perfectly in the square center.
        """
        x, y, z = self.rc_to_world(row, col)
        return (x + self.piece_align_dx, y, z + self.piece_align_dz)

    def world_to_rc(self, x: float, z: float) -> Optional[Tuple[int, int]]:
        """World point on board plane -> nearest (row, col), or None if off-board."""
        x -= BOARD_OFFSET_X
        z -= BOARD_OFFSET_Z
        col = int(round(x / CELL_SIZE + HALF))
        row = int(round(z / CELL_SIZE + HALF))
        if 0 <= row < self.size and 0 <= col < self.size:
            return row, col
        return None
    # ---------------------------------------------------------------------

    def _create_board_matrix(self) -> None:
        """Create chess board matrix PERFECTLY ALIGNED with pieces"""
        self.board_matrix = []

        print("🏁 Creando matriz del tablero...")

        for row in range(self.size):
            self.board_matrix.append([])

            for col in range(self.size):
                field_id = self._get_next_field_id()

                # Determinar color del campo (patrón de ajedrez)
                is_dark_square = (row + col) % 2 == 1
                field_color = BLACK_COLOR_FIELD if is_dark_square else WHITE_COLOR_FIELD

                # Posición mundial exacta desde el mapeo compartido
                world_x, world_y, world_z = self.rc_to_world(row, col)

                # Crear campo con metadatos completos
                field = {
                    'id': field_id,
                    'name': f"Field_{chr(ord('a') + col)}{row + 1}",
                    'position': [world_x, world_y, world_z],
                    'rotation': [0.0, 0.0, 0.0],
                    'color': field_color,
                    'field_type': ChessFieldType.BLACK if is_dark_square else ChessFieldType.WHITE,
                    'chess_notation': f"{chr(ord('a') + col)}{row + 1}",
                    'user_data': {
                        'ground': True,
                        'droppable': False,
                        'chess_position': {'row': row, 'column': col},
                        'field_id': field_id,
                        'is_dark': is_dark_square
                    }
                }

                self.fields[field_id] = field
                self.board_matrix[row].append(field_id)

                # Debug info
                square_name = field['chess_notation']
                color_name = "Oscuro" if is_dark_square else "Claro"
                print(f"  🏁 Campo {square_name} en ({world_x:.1f}, {world_y:.1f}, {world_z:.1f}) - {color_name}")

        print(f"✅ Matriz del tablero creada: {len(self.fields)} campos")

    def _create_physics_body(self) -> None:
        """
        Create physics body for the chess board
        Equivalent to createPsychicsBody() in TypeScript
        """
        self.physics_body = {
            'mass': 0,
            'shape': 'box',
            'size': [self.size, self.size, self.size],
            'position': [0, -self.size, 0],
            'type': 'static',
            'friction': 0.8,
            'restitution': 0.1
        }
        print("🔧 Cuerpo físico del tablero creado")

    def _init_chess_base(self) -> None:
        """
        Initialize the chess base model
        Equivalent to initChessBase() in TypeScript
        """
        try:
            print("🔧 Inicializando base del tablero...")
            model = self.chess_base.init_model(self.loader)
            if model:
                self.add(self.chess_base)
                print("✅ Base del tablero inicializada correctamente")
            else:
                print("⚠️  Modelo de base falló, usando fallback")
        except Exception as e:
            print(f"❌ Error inicializando base del tablero: {e}")

    def _create_drop_circle(self) -> Dict[str, Any]:
        """
        Create a drop circle for indicating valid moves (visual hint)
        """
        circle_id = self._get_next_circle_id()
        circle = {
            'id': circle_id,
            'radius': 0.35,
            'segments': 24,
            'color': (1.0, 0.8, 0.0),
            'border_color': (0.8, 0.6, 0.0),
            'position': [0.0, 0.015, 0.0],
            'rotation': [-math.pi / 2, 0.0, 0.0],
            'thickness': 0.05,
            'animated': True,
            'alpha': 0.8
        }
        return circle

    # ---------- Rendering ----------
    def _render_field(self, field: Dict[str, Any]) -> None:
        """Render chess field with enhanced visuals"""
        if not field:
            return

        glPushMatrix()

        # Position
        pos = field['position']
        glTranslatef(pos[0], pos[1], pos[2])

        # Colors
        color = field['color']
        if field['user_data']['is_dark']:
            adjusted_color = (color[0] * 1.1, color[1] * 1.1, color[2] * 1.1)
        else:
            adjusted_color = color
        glColor3f(*adjusted_color)

        # Flat shaded squares
        glDisable(GL_LIGHTING)
        glDisable(GL_CULL_FACE)

        # Each field is exactly 1.0 x 1.0 units, centered at (0,0)
        half_size = 0.5
        thickness = self.field_thickness

        glBegin(GL_QUADS)

        # TOP
        glNormal3f(0, 1, 0)
        glVertex3f(-half_size, thickness, -half_size)
        glVertex3f(+half_size, thickness, -half_size)
        glVertex3f(+half_size, thickness, +half_size)
        glVertex3f(-half_size, thickness, +half_size)

        # BOTTOM
        glNormal3f(0, -1, 0)
        glVertex3f(-half_size, 0.0, -half_size)
        glVertex3f(-half_size, 0.0, +half_size)
        glVertex3f(+half_size, 0.0, +half_size)
        glVertex3f(+half_size, 0.0, -half_size)

        # SIDES
        # Front
        glNormal3f(0, 0, 1)
        glVertex3f(-half_size, 0.0, +half_size)
        glVertex3f(-half_size, thickness, +half_size)
        glVertex3f(+half_size, thickness, +half_size)
        glVertex3f(+half_size, 0.0, +half_size)
        # Back
        glNormal3f(0, 0, -1)
        glVertex3f(-half_size, 0.0, -half_size)
        glVertex3f(+half_size, 0.0, -half_size)
        glVertex3f(+half_size, thickness, -half_size)
        glVertex3f(-half_size, thickness, -half_size)
        # Left
        glNormal3f(-1, 0, 0)
        glVertex3f(-half_size, 0.0, -half_size)
        glVertex3f(-half_size, thickness, -half_size)
        glVertex3f(-half_size, thickness, +half_size)
        glVertex3f(-half_size, 0.0, +half_size)
        # Right
        glNormal3f(1, 0, 0)
        glVertex3f(+half_size, 0.0, -half_size)
        glVertex3f(+half_size, 0.0, +half_size)
        glVertex3f(+half_size, thickness, +half_size)
        glVertex3f(+half_size, thickness, -half_size)

        glEnd()

        glEnable(GL_CULL_FACE)
        glEnable(GL_LIGHTING)

        glPopMatrix()

    def _render_drop_circle(self, circle: Dict[str, Any]) -> None:
        """Simple ring indicator drawn above the square"""
        if not circle:
            return

        glPushMatrix()
        glDisable(GL_LIGHTING)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        x, y, z = circle['position']
        glTranslatef(x, y, z)

        inner_r = max(0.0, circle['radius'] - circle['thickness'])
        outer_r = circle['radius']
        segs = max(12, int(circle['segments']))

        # Filled ring (triangle strip)
        glColor4f(circle['color'][0], circle['color'][1], circle['color'][2], circle.get('alpha', 0.8))
        glBegin(GL_TRIANGLE_STRIP)
        for i in range(segs + 1):
            a = 2.0 * math.pi * i / segs
            ca, sa = math.cos(a), math.sin(a)
            glVertex3f(ca * outer_r, 0.0, sa * outer_r)
            glVertex3f(ca * inner_r, 0.0, sa * inner_r)
        glEnd()

        # Border
        glLineWidth(2.0)
        glColor4f(circle['border_color'][0], circle['border_color'][1], circle['border_color'][2], 1.0)
        glBegin(GL_LINE_LOOP)
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            glVertex3f(math.cos(a) * outer_r, 0.0, math.sin(a) * outer_r)
        glEnd()
        glLineWidth(1.0)

        glDisable(GL_BLEND)
        glEnable(GL_LIGHTING)
        glPopMatrix()

    def _render_board_border(self) -> None:
        """Render decorative border around the board"""
        if not self.show_border:
            return

        glDisable(GL_LIGHTING)
        glColor3f(0.4, 0.3, 0.2)  # Dark brown border
        glLineWidth(2.0)

        board_size = 4.0  # half the side (8 / 2)
        border_offset = board_size + 0.5

        glBegin(GL_LINE_LOOP)
        glVertex3f(-border_offset, 0.01, -border_offset)
        glVertex3f(+border_offset, 0.01, -border_offset)
        glVertex3f(+border_offset, 0.01, +border_offset)
        glVertex3f(-border_offset, 0.01, +border_offset)
        glEnd()

        glLineWidth(1.0)
        glEnable(GL_LIGHTING)

    def _render_coordinate_labels(self) -> None:
        """Render coordinate labels (A-H, 1-8) around the board"""
        if not self.show_coordinates:
            return
        # Text rendering omitted (needs freetype or similar)

    # ---------- Public API ----------
    def mark_plane_as_droppable(self, row: int, column: int) -> None:
        """Mark a field as droppable and show indicator"""
        if row < 0 or row >= self.size or column < 0 or column >= self.size:
            print(f"⚠️  Intento de marcar campo inválido: ({row}, {column})")
            return

        plane_id = self.board_matrix[row][column]
        field = self.fields.get(plane_id)
        if not field:
            print(f"❌ No se encontró el campo con ID {plane_id}")
            return

        field['user_data']['droppable'] = True

        drop_circle = self._create_drop_circle()
        field_pos = field['position']
        drop_circle['position'] = [field_pos[0], 0.015, field_pos[2]]

        circle_id = drop_circle['id']
        self.drop_circles[circle_id] = drop_circle

        self.currently_droppable.append(DroppableField(plane_id=plane_id, circle_id=circle_id))

        square_name = field['chess_notation']
        print(f"  🎯 Campo {square_name} marcado como destino válido")

    def clear_marked_planes(self) -> None:
        """Clear all marked droppable planes"""
        cleared_count = len(self.currently_droppable)

        # remove circles
        for droppable_field in self.currently_droppable:
            if droppable_field.plane_id in self.fields:
                self.fields[droppable_field.plane_id]['user_data']['droppable'] = False
            if droppable_field.circle_id in self.drop_circles:
                del self.drop_circles[droppable_field.circle_id]

        self.currently_droppable.clear()

        if cleared_count > 0:
            print(f"  🧹 Limpiados {cleared_count} indicadores de movimiento")

    def get_field_id(self, row: int, column: int) -> Optional[Id]:
        """Get field ID at position"""
        if (row < 0 or row >= self.size or column < 0 or column >= self.size):
            return None
        return self.board_matrix[row][column]

    def get_field(self, row: int, column: int) -> Optional[Dict[str, Any]]:
        """Get field object at position"""
        field_id = self.get_field_id(row, column)
        if field_id is None:
            return None
        return self.fields.get(field_id)

    def get_field_by_notation(self, notation: str) -> Optional[Dict[str, Any]]:
        """Get field by chess notation (e.g. 'e4')"""
        if len(notation) != 2:
            return None
        file_char = notation[0].lower()
        rank_char = notation[1]
        if file_char < 'a' or file_char > 'h':
            return None
        try:
            rank = int(rank_char)
            if rank < 1 or rank > 8:
                return None
        except ValueError:
            return None
        column = ord(file_char) - ord('a')
        row = rank - 1
        return self.get_field(row, column)

    def get_object_by_id(self, object_id: Id) -> Optional[Dict[str, Any]]:
        """Get object by ID (field or circle)"""
        if object_id in self.fields:
            return self.fields[object_id]
        if object_id in self.drop_circles:
            return self.drop_circles[object_id]
        return None

    def is_field_droppable(self, row: int, column: int) -> bool:
        """Check if a field is currently droppable"""
        field = self.get_field(row, column)
        if not field:
            return False
        return field['user_data'].get('droppable', False)

    def get_droppable_fields(self) -> List[ChessPosition]:
        """Get list of all currently droppable field positions"""
        droppable_positions: List[ChessPosition] = []
        for droppable_field in self.currently_droppable:
            field = self.fields.get(droppable_field.plane_id)
            if field:
                chess_pos = field['user_data']['chess_position']
                droppable_positions.append(
                    ChessPosition(row=chess_pos['row'], column=chess_pos['column'])
                )
        return droppable_positions

    def init(self) -> Dict[str, Any]:
        """
        Initialize the chess board
        Returns physics body instead of Cannon.js Body
        """
        print("🏁 Inicializando tablero de ajedrez...")

        # Create board matrix (now using shared mapping)
        self._create_board_matrix()

        # Center the board (equivalent to centerMiddle(this))
        center_middle(self)

        # Create physics body & base
        self._create_physics_body()
        self._init_chess_base()

        # Put physics under the board so visual Y stays on SURFACE_Y
        if self.physics_body:
            self.physics_body['position'] = [self.position[0], -self.size, self.position[2]]

        print(f"✅ Tablero de ajedrez inicializado ({self.size}x{self.size} campos)")
        return self.physics_body

    def update(self) -> None:
        """Update chess board (sync physics & base)"""
        if self.physics_body:
            body_pos = self.physics_body['position']
            self.position[0] = body_pos[0]
            self.position[1] = body_pos[1] + self.size  # Adjust for physics offset
            self.position[2] = body_pos[2]

        if self.chess_base:
            self.chess_base.update_self()

    def render_self(self) -> None:
        """Render the chess board (border -> fields -> labels -> circles)"""
        self._render_board_border()
        for field in self.fields.values():
            self._render_field(field)
        self._render_coordinate_labels()
        for circle in self.drop_circles.values():
            self._render_drop_circle(circle)

    def dispose(self) -> None:
        """Dispose chess board resources"""
        print("🧹 Limpiando tablero de ajedrez...")
        self.clear_marked_planes()
        if self.chess_base:
            self.chess_base.dispose()
        self.fields.clear()
        self.drop_circles.clear()
        self.board_matrix.clear()
        self.currently_droppable.clear()
        super().dispose()
        print("✅ Tablero de ajedrez limpiado")
