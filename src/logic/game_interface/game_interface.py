"""
Game Interface for Chess 3D OpenGL - ACTUALIZADO
Handles UI elements, score tracking, and user interactions
Console-based version since we don't have DOM
TYPES INTEGRADOS desde types.py
"""

import chess
from typing import Optional, Callable, List
from ...constants.piece_icons import WHITE_ICONS, BLACK_ICONS

# Types integrados (anteriormente en types.py)
OnPromoteBtnClick = Callable[[chess.PieceType], None]
PromotablePieces = chess.PieceType  # QUEEN, ROOK, BISHOP, KNIGHT


class GameInterface:
    """
    Game interface manager equivalent to GameInterface.ts
    Adapted for console/terminal interface instead of DOM
    MEJORADO con mejor UI y gestión de estado
    """
    
    def __init__(self):
        # Score tracking
        self.white_score: List[str] = []
        self.black_score: List[str] = []
        
        # State
        self.player_color: Optional[chess.Color] = None
        self.opponent_thinking: bool = False
        self.promotion_active: bool = False
        self.game_active: bool = False
        
        # Promotable pieces (equivalent to original)
        self.promotable: List[chess.PieceType] = [
            chess.QUEEN,
            chess.ROOK, 
            chess.BISHOP,
            chess.KNIGHT
        ]
        
        # UI styling
        self.ui_width = 60
        self.separator = "=" * self.ui_width
        self.half_separator = "-" * self.ui_width
    
    def _piece_symbol_to_icon(self, piece_symbol: str, is_white: bool) -> str:
        """Convert piece symbol to unicode icon"""
        symbol_map = {
            'p': 'p', 'r': 'r', 'n': 'n', 
            'b': 'b', 'q': 'q', 'k': 'k'
        }
        
        mapped_symbol = symbol_map.get(piece_symbol.lower(), piece_symbol.lower())
        icons = WHITE_ICONS if is_white else BLACK_ICONS
        
        return icons.get(mapped_symbol, piece_symbol)
    
    def _get_piece_name(self, piece_type: chess.PieceType) -> str:
        """Get human-readable piece name"""
        names = {
            chess.QUEEN: "Reina",
            chess.ROOK: "Torre", 
            chess.BISHOP: "Alfil",
            chess.KNIGHT: "Caballo",
            chess.PAWN: "Peón",
            chess.KING: "Rey"
        }
        return names.get(piece_type, "Pieza")
    
    def _display_score_update(self) -> None:
        """Display current score in console with improved formatting"""
        print("\n" + self.separator)
        print("                    📊 MARCADOR")
        print(self.separator)
        
        # Prepare score displays
        white_pieces = " ".join(self.white_score) if self.white_score else "---"
        black_pieces = " ".join(self.black_score) if self.black_score else "---"
        
        # Show from player perspective
        if self.player_color == chess.WHITE:
            print(f"  🤍 TÚ (Blancas):     {white_pieces}")
            print(f"  🖤 OPONENTE (Negras): {black_pieces}")
        else:
            print(f"  🖤 TÚ (Negras):      {black_pieces}")
            print(f"  🤍 OPONENTE (Blancas): {white_pieces}")
        
        print(self.separator + "\n")
    
    def _display_game_status(self) -> None:
        """Display current game status"""
        if not self.game_active:
            return
        
        print(f"\n{self.half_separator}")
        
        if self.opponent_thinking:
            print("  🤔 El oponente está pensando...")
        elif self.promotion_active:
            print("  👑 Promoción de peón en curso...")
        else:
            color_name = "Blancas" if self.player_color == chess.WHITE else "Negras"
            print(f"  🎮 Tu turno ({color_name})")
        
        print(f"{self.half_separator}")
    
    def _display_promotion_dialog(self, player_color: chess.Color, callback: OnPromoteBtnClick) -> None:
        """Display promotion dialog in console with enhanced UI"""
        print("\n" + self.separator)
        print("                 👑 PROMOCIÓN DE PEÓN")
        print(self.separator)
        print("  ¡Tu peón ha llegado al final del tablero!")
        print("  Elige una pieza para promocionar:")
        print()
        
        for i, piece_type in enumerate(self.promotable, 1):
            piece_name = self._get_piece_name(piece_type)
            icon = self._piece_symbol_to_icon(
                chess.piece_name(piece_type)[0], 
                player_color == chess.WHITE
            )
            
            print(f"    {i}. {icon} {piece_name}")
        
        print(self.separator)
        print("  💡 Tip: La Reina es generalmente la mejor opción")
        print(self.separator)
        
        # Get user input with improved error handling
        while True:
            try:
                choice = input("  👆 Elige tu opción (1-4): ").strip()
                
                if choice == "":
                    continue
                
                choice_num = int(choice)
                
                if 1 <= choice_num <= 4:
                    selected_piece = self.promotable[choice_num - 1]
                    piece_name = self._get_piece_name(selected_piece)
                    print(f"  ✅ ¡Has elegido: {piece_name}!")
                    print(self.separator + "\n")
                    callback(selected_piece)
                    break
                else:
                    print("  ❌ Opción inválida. Por favor elige 1, 2, 3 o 4.")
                    
            except ValueError:
                print("  ❌ Por favor introduce un número válido (1-4).")
            except KeyboardInterrupt:
                print("\n  ⚠️ No puedes cancelar la promoción. Elige una pieza.")
    
    def _display_welcome_message(self) -> None:
        """Display welcome message when game starts"""
        print("\n" + self.separator)
        print("                 🏁 ¡PARTIDA INICIADA!")
        print(self.separator)
        
        color_name = "Blancas" if self.player_color == chess.WHITE else "Negras"
        color_emoji = "🤍" if self.player_color == chess.WHITE else "🖤"
        
        print(f"  {color_emoji} Juegas con las piezas {color_name}")
        print("  🎯 Objetivo: Dar jaque mate al rey enemigo")
        print()
        print("  🖱️  Controles:")
        print("    • Click izquierdo: Seleccionar/mover pieza")
        print("    • Click derecho + arrastrar: Rotar cámara")
        print("    • Rueda del ratón: Zoom")
        print()
        print("  ⌨️  Atajos de teclado:")
        print("    • R: Reiniciar partida")
        print("    • M: Menú principal")
        print("    • F1: Ayuda")
        print(self.separator)
        
        self._display_score_update()
    
    # Public methods (equivalent to original TypeScript methods)
    
    def add_to_white_score(self, piece_type: str) -> None:
        """
        Add captured piece to white's score
        Equivalent to addToWhiteScore() in TypeScript
        """
        if piece_type:
            icon = self._piece_symbol_to_icon(piece_type, False)  # Black piece captured
            self.white_score.append(icon)
            
            piece_name = self._get_piece_name(getattr(chess, piece_type.upper(), None))
            print(f"  🤍 ¡Capturaste un {piece_name}! {icon}")
            
            self._display_score_update()
    
    def add_to_black_score(self, piece_type: str) -> None:
        """
        Add captured piece to black's score
        Equivalent to addToBlackScore() in TypeScript
        """
        if piece_type:
            icon = self._piece_symbol_to_icon(piece_type, True)  # White piece captured
            self.black_score.append(icon)
            
            piece_name = self._get_piece_name(getattr(chess, piece_type.upper(), None))
            print(f"  🖤 El oponente capturó tu {piece_name} {icon}")
            
            self._display_score_update()
    
    def enable_promotion_buttons(self, player_color: chess.Color, callback: OnPromoteBtnClick) -> None:
        """
        Enable promotion selection
        Equivalent to enablePromotionButtons() in TypeScript
        """
        self.promotion_active = True
        print("\n  👑 ¡Promoción de peón disponible!")
        self._display_promotion_dialog(player_color, callback)
        self.promotion_active = False
    
    def enable_opponent_turn_notification(self) -> None:
        """
        Show opponent thinking notification
        Equivalent to enableOpponentTurnNotification() in TypeScript
        """
        if not self.opponent_thinking:
            self.opponent_thinking = True
            print("\n  🤔 El oponente está calculando su jugada...")
            self._display_game_status()
    
    def disable_opponent_turn_notification(self) -> None:
        """
        Hide opponent thinking notification
        Equivalent to disableOpponentTurnNotification() in TypeScript
        """
        if self.opponent_thinking:
            self.opponent_thinking = False
            print("  ✅ ¡El oponente ha movido!")
            print("  🎮 Es tu turno")
            self._display_game_status()
    
    def show_move_hint(self, from_square: str, to_square: str) -> None:
        """Show move hint to player"""
        print(f"  💡 Sugerencia: {from_square} → {to_square}")
    
    def show_check_warning(self, in_check: bool) -> None:
        """Show check warning"""
        if in_check:
            print("\n" + "⚠️" * 20)
            print("         🔴 ¡JAQUE! 🔴")
            print("    Tu rey está en peligro")
            print("     Debes mover el rey")
            print("⚠️" * 20 + "\n")
    
    def show_checkmate_message(self, player_won: bool) -> None:
        """Show checkmate message"""
        print("\n" + "🏁" * 20)
        if player_won:
            print("         🎉 ¡VICTORIA! 🎉")
            print("    ¡Has dado jaque mate!")
        else:
            print("         💀 DERROTA 💀")
            print("    Te han dado jaque mate")
        print("🏁" * 20 + "\n")
    
    def init(self, player_color: chess.Color) -> None:
        """
        Initialize the game interface
        Equivalent to init() in TypeScript
        """
        self.player_color = player_color
        self.white_score = []
        self.black_score = []
        self.opponent_thinking = False
        self.promotion_active = False
        self.game_active = True
        
        # Display welcome message
        self._display_welcome_message()
    
    def cleanup(self) -> None:
        """
        Cleanup the interface
        Equivalent to cleanup() in TypeScript
        """
        self.white_score = []
        self.black_score = []
        self.opponent_thinking = False
        self.promotion_active = False
        self.player_color = None
        self.game_active = False
        
        print("\n" + self.separator)
        print("                🧹 PARTIDA FINALIZADA")
        print(self.separator)
        print("  Gracias por jugar Chess 3D!")
        print(self.separator + "\n")