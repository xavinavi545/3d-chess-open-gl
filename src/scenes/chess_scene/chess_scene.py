from __future__ import annotations

import math
from typing import Any, Optional, Tuple, List

import numpy as np
import pygame
import chess
from OpenGL.GL import *
from OpenGL.GLU import *

from ..basic_scene.basic_scene import BasicScene, BasicSceneProps, LightOptions
from ...logic.chess_game_engine.chess_game_engine import ChessGameEngine, ActionResult
from ...constants.piece_icons import PIECE_ICONS


class _WorldAdapter:
    """Tiny shim so the scene doesn't care what your world actually is."""
    def __init__(self, backing=None):
        self._backing = backing
        self.bodies: List[Any] = []
    def add_body(self, body): 
        if body is not None: self.bodies.append(body)
    def remove_body(self, body):
        try: self.bodies.remove(body)
        except ValueError: pass
    def step(self, dt): 
        pass


class ChessScene(BasicScene):
    """Chess scene with LMB drag/drop and RMB orbit camera."""
    def __init__(self, props: BasicSceneProps):
        super().__init__(props)

        raw_world = getattr(self, "world", None) or getattr(props, "world", None)
        world = raw_world if hasattr(raw_world, "add_body") else _WorldAdapter(raw_world)

        self.chess_game_engine: ChessGameEngine = ChessGameEngine(world, props.loading_manager)

        # Camera
        self._cam_target = np.array([0.0, 0.0, 0.0], dtype=float)
        self._cam_radius = 18.0
        self._cam_yaw_deg = 45.0
        self._cam_pitch_deg = 35.0
        self._pitch_min, self._pitch_max = -80.0, 80.0
        self._orbit_sensitivity = 0.25

        # Input state
        self._dragging_piece = False
        self._dragging_camera = False
        self._last_mouse = (0, 0)
        self._drag_align_dx = 0.0
        self._drag_align_dz = 0.0
        self._selected_piece: Optional[Any] = None

        # Picking
        self._cell_size = 1.0
        self._select_radius = 0.45

        # UI
        self._font: Optional[pygame.font.Font] = None

        # Promotion modal
        self._promo_active = False
        self._promo_choices: List[int] = []
        self._promo_color: chess.Color = chess.WHITE
        self._promo_buttons: List[Tuple[pygame.Rect, int]] = []
        self._promo_started_ms: int = 0
        self._promo_timeout_ms: int = 3000  # auto-queen fallback

        self._game_started = False

    # ---------------- lifecycle ----------------

    def init(self) -> None:
        print("🏁 Initializing chess scene.")
        self._setup_lights()
        self._apply_camera()

        # Disable any built-in zoom/orbit in parent if present
        if getattr(self, "orbitals", None):
            self.orbitals.enable_zoom = False
            self.orbitals.auto_rotate = False

        self.chess_game_engine.init()
        board = self.chess_game_engine.chess_board
        self._cell_size = float(getattr(board, "cell_size", getattr(board, "tile_size", 1.0)))
        self._select_radius = 0.45 * self._cell_size

        self.add(board)
        for p in self.chess_game_engine.get_all_pieces():
            self.add(p)

        try:
            self._font = pygame.font.SysFont("Segoe UI", 20)
        except Exception:
            self._font = pygame.font.Font(None, 20)

        print("✅ Chess scene initialized")

    def start(self, on_end_game) -> None:
        side = self.chess_game_engine.start(
            ai_move_callback=self._on_ai_move,
            on_end_game=on_end_game,
            on_promotion=self._on_promotion,
        )
        if side == chess.WHITE:
            self._cam_yaw_deg = 45.0
            self._cam_pitch_deg = 35.0
            self._cam_radius = 18.0
            self._apply_camera()
        self._game_started = True

    def update(self) -> None:
        self.chess_game_engine.update()

        # Promotion modal auto-timeout -> queen
        if self._promo_active and (pygame.time.get_ticks() - self._promo_started_ms) > self._promo_timeout_ms:
            self._promo_active = False
            self._promo_buttons.clear()
            res = self.chess_game_engine.confirm_promotion(chess.QUEEN)
            if res:
                self._on_action_performed(res)

        super().update()

    def cleanup(self) -> None:
        print("🧹 Cleaning up chess scene...")
        self.chess_game_engine.cleanup()
        super().cleanup()
        self._game_started = False
        print("✅ Chess scene cleaned up")

    # ---------------- input ----------------

    def handle_event(self, event: pygame.event.Event) -> bool:
        # Promotion modal clicks
        if self._promo_active:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                x, y = event.pos
                for rect, ptype in self._promo_buttons:
                    if rect.collidepoint(x, y):
                        res = self.chess_game_engine.confirm_promotion(ptype)
                        self._promo_active = False
                        self._promo_buttons.clear()
                        if res:
                            self._on_action_performed(res)
                        return True
            return True  # swallow all input while modal is open

        # LMB -> pick / drag piece
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if not self._game_started: return True
            mx, my = event.pos
            piece = self._nearest_piece_to_mouse(mx, my)
            if piece is not None:
                self.chess_game_engine.select(piece)
                self._selected_piece = piece
                self._compute_drag_align(piece)
                self._dragging_piece = True
            return True

        # RMB -> start orbit
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            if not self._game_started: return True
            self._dragging_camera = True
            self._last_mouse = event.pos
            return True

        if event.type == pygame.MOUSEMOTION:
            if not self._game_started: return True
            mx, my = event.pos

            if self._dragging_piece and self.chess_game_engine.is_any_selected():
                board = self.chess_game_engine.chess_board
                hit = self._intersect_board_plane(mx, my)
                if hit:
                    x, z = hit
                    rc = board.world_to_rc(x, z)
                    if rc:
                        r, c = rc
                        cx, y0, cz = board.rc_to_world(r, c)
                        # keep the same offset you grabbed with
                        self.chess_game_engine.move_selected_piece(
                            cx + self._drag_align_dx, cz + self._drag_align_dz
                        )
                return True

            if self._dragging_camera:
                dx = mx - self._last_mouse[0]
                dy = my - self._last_mouse[1]
                self._orbit_by(dx, dy)
                self._last_mouse = (mx, my)
                return True

        # LMB up -> drop piece
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if not self._game_started: return True
            if self._dragging_piece and self.chess_game_engine.is_any_selected():
                board = self.chess_game_engine.chess_board
                # prefer drop under the *piece* (more forgiving), fallback to mouse ray
                field = None
                if self._selected_piece is not None:
                    px, py, pz = self._get_piece_world_pos(self._selected_piece)
                    target_x = px - self._drag_align_dx
                    target_z = pz - self._drag_align_dz
                    rc = board.world_to_rc(target_x, target_z)
                    if rc:
                        field = board.get_field(*rc)
                if field is None:
                    mx, my = event.pos
                    field = self._field_under_mouse(mx, my)

                result = self.chess_game_engine.deselect(field)
                if result:
                    self._on_action_performed(result)

            self._dragging_piece = False
            self._selected_piece = None
            return True

        # RMB up -> stop orbit
        if event.type == pygame.MOUSEBUTTONUP and event.button == 3:
            self._dragging_camera = False
            return True

        # Wheel -> zoom
        if event.type == pygame.MOUSEWHEEL:
            self._cam_radius *= 0.90 if event.y > 0 else 1.10
            self._cam_radius = max(5.0, min(60.0, self._cam_radius))
            self._apply_camera()
            return True

        return super().handle_event(event)

    # ---------------- overlay ----------------

    def render_overlay(self, surface: pygame.Surface) -> None:
        if self._font is None:
            try: self._font = pygame.font.SysFont("Segoe UI", 20)
            except Exception: self._font = pygame.font.Font(None, 20)

        hint = "LMB: Seleccionar/Mover • RMB: Orbitar • Rueda: Zoom"
        img = self._font.render(hint, True, (220, 226, 236))
        surface.blit(img, (12, 10))

        if self._promo_active:
            self._draw_promotion_modal(surface)

    def _draw_promotion_modal(self, s: pygame.Surface) -> None:
        W, H = s.get_size()
        overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 120))
        s.blit(overlay, (0, 0))
        mw, mh = 360, 140
        mx, my = (W - mw) // 2, (H - mh) // 2
        pygame.draw.rect(s, (26, 32, 44), pygame.Rect(mx, my, mw, mh), border_radius=14)
        title = "Elige promoción" if self._promo_color == chess.WHITE else "Promoción (Negras)"
        s.blit(self._font.render(title, True, (255, 255, 255)), (mx + 16, my + 12))

        self._promo_buttons.clear()
        choices = self._promo_choices or [chess.QUEEN, chess.ROOK, chess.BISHOP, chess.KNIGHT]
        bx, by, bw, bh, gap = mx + 20, my + 56, 70, 54, 10
        for ptype in choices:
            rect = pygame.Rect(bx, by, bw, bh)
            pygame.draw.rect(s, (44, 52, 70), rect, border_radius=10)
            pygame.draw.rect(s, (88, 98, 120), rect, width=2, border_radius=10)
            icon = PIECE_ICONS[(ptype, self._promo_color)]
            img = self._font.render(icon, True, (240, 240, 240))
            iw, ih = img.get_size()
            s.blit(img, (rect.x + (bw - iw)//2, rect.y + (bh - ih)//2))
            self._promo_buttons.append((rect, ptype))
            bx += bw + gap

    # ---------------- callbacks from engine ----------------

    def _on_ai_move(self, result: ActionResult) -> None:
        # Hook for HUD if you add one later
        pass

    def _on_promotion(self, payload: dict) -> None:
        self._promo_active = True
        self._promo_color = chess.WHITE if payload.get("color", True) else chess.BLACK
        self._promo_choices = list(payload.get("choices", []))
        self._promo_started_ms = pygame.time.get_ticks()

    def _on_action_performed(self, result: ActionResult) -> None:
        # Hook for HUD if you add one later
        pass

    # ---------------- picking/helpers ----------------

    def _nearest_piece_to_mouse(self, mx: int, my: int):
        hit = self._intersect_board_plane(mx, my)
        if not hit:
            return None
        hx, hz = hit
        best, best_d2 = None, (self._select_radius) ** 2
        for p in self.chess_game_engine.get_all_pieces():
            if not getattr(p, "on_board", True):
                continue
            px, py, pz = self._get_piece_world_pos(p)
            d2 = (px - hx) ** 2 + (pz - hz) ** 2
            if d2 <= best_d2:
                best, best_d2 = p, d2
        if best is not None:
            return best
        rc = self.chess_game_engine.chess_board.world_to_rc(hx, hz)
        if not rc:
            return None
        r, c = rc
        return self.chess_game_engine.get_piece_at(r, c)

    def _get_piece_world_pos(self, piece: Any) -> Tuple[float, float, float]:
        p = getattr(piece, "position", None)
        if p is None and hasattr(piece, "get_world_position"):
            p = piece.get_world_position()
        if p is None:
            return 0.0, 0.0, 0.0
        if isinstance(p, (list, tuple, np.ndarray)):
            return float(p[0]), float(p[1]), float(p[2])
        return float(p[0]), float(p[1]), float(p[2])

    def _compute_drag_align(self, piece: Any) -> None:
        """Remember where inside the square we grabbed the piece, so drop is forgiving."""
        try:
            px, py, pz = self._get_piece_world_pos(piece)
            board = self.chess_game_engine.chess_board
            rc = board.world_to_rc(px, pz)
            if not rc:
                self._drag_align_dx = 0.0
                self._drag_align_dz = 0.0
                return
            r, c = rc
            cx, y0, cz = board.rc_to_world(r, c)
            self._drag_align_dx = px - cx
            self._drag_align_dz = pz - cz
        except Exception:
            self._drag_align_dx = 0.0
            self._drag_align_dz = 0.0

    def _orbit_by(self, dx: float, dy: float) -> None:
        self._cam_yaw_deg += dx * self._orbit_sensitivity
        self._cam_pitch_deg += dy * self._orbit_sensitivity
        self._cam_pitch_deg = max(self._pitch_min, min(self._pitch_max, self._cam_pitch_deg))
        self._apply_camera()

    def _apply_camera(self) -> None:
        if not getattr(self, "camera", None):
            return
        yaw = math.radians(self._cam_yaw_deg)
        pitch = math.radians(self._cam_pitch_deg)
        r = float(self._cam_radius)
        cx = self._cam_target[0] + r * math.cos(pitch) * math.sin(yaw)
        cy = self._cam_target[1] + r * math.sin(pitch)
        cz = self._cam_target[2] + r * math.cos(pitch) * math.cos(yaw)
        if hasattr(self.camera, "set_position"):
            self.camera.set_position(cx, cy, cz)
        else:
            self.camera.position = np.array([cx, cy, cz], dtype=float)
        if hasattr(self.camera, "look_at"):
            self.camera.look_at(*self._cam_target)

    def _setup_lights(self) -> None:
        if not hasattr(self, "setup_light"):
            return
        self.setup_light(LightOptions(color=(1.0, 1.0, 1.0), position=(0.0, 8.0, -8.0), intensity=3.0, look_at=(0.0, 0.0, 0.0)))
        self.setup_light(LightOptions(color=(1.0, 1.0, 1.0), position=(5.0, 10.0, 0.0), intensity=8.0, look_at=(0.0, 0.0, 0.0), cast_shadow=True))
        self.setup_light(LightOptions(color=(1.0, 1.0, 1.0), position=(0.0, 8.0, 8.0), intensity=3.0, look_at=(0.0, 0.0, 0.0)))

    def _field_under_mouse(self, mx: int, my: int):
        hit = self._intersect_board_plane(mx, my)
        if not hit:
            return None
        x, z = hit
        rc = self.chess_game_engine.chess_board.world_to_rc(x, z)
        if not rc:
            return None
        r, c = rc
        return self.chess_game_engine.chess_board.get_field(r, c)

    def _intersect_board_plane(self, mx: int, my: int) -> Optional[Tuple[float, float]]:
        # Prefer engine’s helper if available
        if hasattr(self, "game") and hasattr(self.game, "raycast_to_plane"):
            y = self.chess_game_engine.chess_board.board_elevation
            try:
                res = self.game.raycast_to_plane(mx, my, y)
                return None if res is None else (float(res[0]), float(res[1]))
            except Exception:
                pass

        # GL fallback
        try:
            vp = glGetIntegerv(GL_VIEWPORT)
            proj = glGetDoublev(GL_PROJECTION_MATRIX)
            model = glGetDoublev(GL_MODELVIEW_MATRIX)
            surf = pygame.display.get_surface()
            H = surf.get_height()
            near = np.array(gluUnProject(float(mx), float(H - my), 0.0, model, proj, vp), dtype=float)
            far  = np.array(gluUnProject(float(mx), float(H - my), 1.0, model, proj, vp), dtype=float)
            d = far - near
            n = np.linalg.norm(d)
            if n < 1e-9:
                return None
            d /= n
            yplane = float(self.chess_game_engine.chess_board.board_elevation)
            if abs(d[1]) < 1e-8:
                return None
            t = (yplane - near[1]) / d[1]
            if t < 0:
                return None
            p = near + t * d
            return float(p[0]), float(p[2])
        except Exception:
            return None
