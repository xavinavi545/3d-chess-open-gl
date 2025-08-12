# src/ui/menu_system.py
from __future__ import annotations
import pygame
from enum import Enum
from dataclasses import dataclass, field
from typing import Callable, Optional, List, Tuple

# Keep same enum names/values your Game uses
class MenuState(Enum):
    MAIN_MENU = "main_menu"
    IN_GAME   = "in_game"      # used as "pause menu" when overlay is visible
    SETTINGS  = "settings"
    GAME_OVER = "game_over"
    HELP      = "help"

@dataclass
class Button:
    text: str
    on_click: Callable[[], None]
    rect: pygame.Rect = field(default_factory=lambda: pygame.Rect(0, 0, 0, 0))
    hovered: bool = False
    enabled: bool = True

class MenuSystem:
    """2D overlay UI drawn into a pygame.Surface that your GL renderer uploads."""

    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.state: MenuState = MenuState.MAIN_MENU
        self.visible = True

        self._buttons: List[Button] = []
        self._game: Optional[object] = None
        self._game_over_msg: Optional[str] = None

        # Colors (RGBA where needed)
        self.c_bg      = (12, 12, 22, 192)
        self.c_card    = (24, 28, 48, 220)
        self.c_white   = (240, 240, 255, 255)
        self.c_muted   = (180, 186, 210, 255)
        self.c_accent  = (90, 140, 255, 255)
        self.c_btn     = (38, 44, 76, 255)
        self.c_btn_hov = (56, 64, 104, 255)
        self.c_red     = (255, 84, 84, 255)

        # Fonts
        if not pygame.font.get_init():
            pygame.font.init()
        self.font_title = pygame.font.SysFont("segoeui,arial,verdana", 48)
        self.font_h2    = pygame.font.SysFont("segoeui,arial,verdana", 30)
        self.font_body  = pygame.font.SysFont("segoeui,arial,verdana", 22)
        self.font_small = pygame.font.SysFont("segoeui,arial,verdana", 16)

        self._rebuild_buttons()

    # ===== Public API expected by Game =====

    def handle_event(self, event: pygame.event.Event, game) -> bool:
        """Return True if UI consumed the event."""
        self._game = game

        # Only handle events while visible (your Game routes this way)
        if not self.visible:
            return False

        if event.type == pygame.KEYDOWN:
            if self.state == MenuState.MAIN_MENU:
                if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_1):
                    self._start_game(); return True
                if event.key == pygame.K_2:
                    self._to_settings(); return True
                if event.key == pygame.K_3:
                    self._to_help(); return True
                if event.key == pygame.K_ESCAPE:
                    self._quit(); return True

            elif self.state == MenuState.IN_GAME:
                if event.key in (pygame.K_ESCAPE, pygame.K_SPACE, pygame.K_RETURN):
                    self._resume(); return True
                if event.key == pygame.K_r:
                    self._restart(); return True
                if event.key == pygame.K_m:
                    self._to_main_menu(); return True
                if event.key == pygame.K_F1:
                    self.toggle_help(); return True

            elif self.state in (MenuState.HELP, MenuState.SETTINGS):
                if event.key in (pygame.K_ESCAPE, pygame.K_SPACE, pygame.K_RETURN):
                    self._back_from_submenu(); return True

            elif self.state == MenuState.GAME_OVER:
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self._restart(); return True
                if event.key == pygame.K_m:
                    self._to_main_menu(); return True
                if event.key == pygame.K_ESCAPE:
                    self._quit(); return True

        if event.type == pygame.MOUSEMOTION:
            mx, my = event.pos
            handled = False
            for b in self._buttons:
                b.hovered = b.enabled and b.rect.collidepoint(mx, my)
                handled = handled or b.hovered
            return handled

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            for b in self._buttons:
                if b.enabled and b.rect.collidepoint(mx, my):
                    b.on_click()
                    return True

        if event.type == pygame.VIDEORESIZE:
            self.width, self.height = event.w, event.h
            self._rebuild_buttons()
            return False

        return False

    def render_overlay(self, surface: pygame.Surface) -> None:
        """Draw overlay onto provided RGBA surface (Game uploads it as GL texture)."""
        if not self.visible:
            return

        # Clear to fully transparent
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))  # 200 alpha
        surface.blit(overlay, (0, 0))


        # Dim full-screen background
        self._draw_rounded_rect(surface, pygame.Rect(0, 0, self.width, self.height), self.c_bg, radius=0)

        # Center card
        card_w = min(760, int(self.width * 0.9))
        card_h = min(560, int(self.height * 0.85))
        card = pygame.Rect((self.width - card_w) // 2, (self.height - card_h) // 2, card_w, card_h)
        self._draw_rounded_rect(surface, card, self.c_card, radius=16)

        # Screens
        if self.state == MenuState.MAIN_MENU:
            self._render_main_menu(surface, card)
        elif self.state == MenuState.IN_GAME:
            self._render_pause(surface, card)  # pause menu
        elif self.state == MenuState.HELP:
            self._render_help(surface, card)
        elif self.state == MenuState.SETTINGS:
            self._render_settings(surface, card)
        elif self.state == MenuState.GAME_OVER:
            self._render_game_over(surface, card)

        # Footer hint
        self._blit_text(surface, "F1: Ayuda   •   ESC: Atrás/Cerrar", self.font_small, self.c_muted,
                        (self.width // 2, card.bottom + 28), center=True)

    def toggle_help(self) -> None:
        self.state = MenuState.HELP
        self.visible = True
        self._rebuild_buttons()

    def show_game_over(self, message: str) -> None:
        self._game_over_msg = message
        self.state = MenuState.GAME_OVER
        self.visible = True
        self._rebuild_buttons()

    # ===== Screen renderers =====

    def _render_main_menu(self, surf: pygame.Surface, card: pygame.Rect):
        self._blit_text(surf, "CHESS 3D — OpenGL", self.font_title, self.c_white,
                        (card.centerx, card.top + 60), center=True)
        self._blit_text(surf, "Elige una opción para comenzar", self.font_body, self.c_muted,
                        (card.centerx, card.top + 100), center=True)
        self._layout_buttons(card, top=card.top + 150,
                             mapping={
                                 "Nueva Partida": self._start_game,
                                 "Configuración": self._to_settings,
                                 "Ayuda": self._to_help,
                                 "Salir": self._quit,
                             })
        self._draw_buttons(surf)

    def _render_pause(self, surf: pygame.Surface, card: pygame.Rect):
        self._blit_text(surf, "Pausa", self.font_title, self.c_white,
                        (card.centerx, card.top + 60), center=True)
        self._blit_text(surf, "ESC/Enter para reanudar", self.font_body, self.c_muted,
                        (card.centerx, card.top + 100), center=True)
        self._layout_buttons(card, top=card.top + 150,
                             mapping={
                                 "▶ Reanudar": self._resume,
                                 "Reiniciar": self._restart,
                                 "Configuración": self._to_settings,
                                 "Ayuda": self._to_help,
                                 "Menú Principal": self._to_main_menu,
                                 "Salir": self._quit,
                             })
        self._draw_buttons(surf)

    def _render_help(self, surf: pygame.Surface, card: pygame.Rect):
        self._blit_text(surf, "Ayuda / Controles", self.font_h2, self.c_white,
                        (card.left + 28, card.top + 28))
        y = card.top + 72
        for ln in [
            "• Click una pieza blanca: seleccionar.",
            "• Click en un cuadro resaltado: mover.",
            "• RMB arrastra: rotar cámara. Rueda: zoom.",
            "• ESC: Pausa/Reanudar   •   R: Reiniciar   •   F1: Ayuda",
        ]:
            self._blit_text(surf, ln, self.font_body, self.c_muted, (card.left + 28, y))
            y += 28
        self._layout_buttons(card, top=card.bottom - 90, mapping={"Atrás": self._back_from_submenu})
        self._draw_buttons(surf)

    def _render_settings(self, surf: pygame.Surface, card: pygame.Rect):
        self._blit_text(surf, "⚙️ Configuración", self.font_h2, self.c_white,
                        (card.left + 28, card.top + 28))
        self._blit_text(surf, "(Demo) Aún sin opciones configurables.", self.font_body, self.c_muted,
                        (card.left + 28, card.top + 64))
        self._layout_buttons(card, top=card.bottom - 90, mapping={"Atrás": self._back_from_submenu})
        self._draw_buttons(surf)

    def _render_game_over(self, surf: pygame.Surface, card: pygame.Rect):
        self._blit_text(surf, "🏁 Partida terminada", self.font_title, self.c_red,
                        (card.centerx, card.top + 56), center=True)
        msg = self._game_over_msg or "El juego ha finalizado."
        self._blit_text(surf, msg, self.font_body, self.c_white,
                        (card.centerx, card.top + 100), center=True)
        self._layout_buttons(card, top=card.top + 160,
                             mapping={
                                 "🔄 Reiniciar": self._restart,
                                 "🏠 Menú Principal": self._to_main_menu,
                                 "❌ Salir": self._quit,
                             })
        self._draw_buttons(surf)

    # ===== Button layout & drawing =====

    def _layout_buttons(self, card: pygame.Rect, top: int, mapping: dict[str, Callable[[], None]]):
        self._buttons = [Button(label, fn) for label, fn in mapping.items()]
        pad_x = 40
        btn_w = card.w - pad_x * 2
        btn_h = 46
        gap = 14
        y = top
        for b in self._buttons:
            b.rect = pygame.Rect(card.left + pad_x, y, btn_w, btn_h)
            y += btn_h + gap

    def _draw_buttons(self, surf: pygame.Surface):
        for b in self._buttons:
            color = self.c_btn_hov if b.hovered and b.enabled else self.c_btn
            self._draw_rounded_rect(surf, b.rect, color, radius=10)
            self._blit_text(surf, b.text, self.font_body, self.c_white, b.rect.center, center=True)

    # ===== Actions wired to Game =====

    def _start_game(self):
        if self._game:
            self._game._start_chess_game()
        self.state = MenuState.IN_GAME
        self.visible = False

    def _resume(self):
        self.visible = False
        self.state = MenuState.IN_GAME

    def _restart(self):
        if self._game:
            self._game._restart_game()

    def _to_main_menu(self):
        self.state = MenuState.MAIN_MENU
        self.visible = True
        if self._game:
            self._game.game_started = False
            self._game.show_start_button = True

    def _to_settings(self):
        self.state = MenuState.SETTINGS
        self.visible = True
        self._rebuild_buttons()

    def _to_help(self):
        self.state = MenuState.HELP
        self.visible = True
        self._rebuild_buttons()

    def _back_from_submenu(self):
        self.state = MenuState.IN_GAME if (self._game and self._game.game_started) else MenuState.MAIN_MENU
        self.visible = (self.state != MenuState.IN_GAME)
        self._rebuild_buttons()

    def _quit(self):
        if self._game:
            self._game._quit_game()

    def _rebuild_buttons(self):
        self._buttons = []  # actual rects built in _layout_buttons

    # ===== Drawing primitives =====

    def _draw_rounded_rect(self, surf: pygame.Surface, rect: pygame.Rect,
                           color: Tuple[int, int, int, int], radius: int = 8):
        tmp = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
        pygame.draw.rect(tmp, color, tmp.get_rect(), border_radius=radius)
        surf.blit(tmp, rect.topleft)

    def _blit_text(self, surf: pygame.Surface, text: str, font: pygame.font.Font,
                   color: Tuple[int, int, int, int], pos: Tuple[int, int], center: bool = False):
        s = font.render(text, True, color[:3])
        r = s.get_rect(center=pos) if center else s.get_rect(topleft=pos)
        surf.blit(s, r)
