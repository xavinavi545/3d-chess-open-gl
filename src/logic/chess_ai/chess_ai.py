import chess
import copy
from typing import Optional, Tuple, Dict, List
from ...constants.chess_weights import PIECE_WEIGHTS, PIECE_SQUARE_TABLES
from ...constants.types import PieceSquareTables, SquareTableKeys
from ...utils.chess import get_matrix_position, is_promotion_move


class ChessAi:
    """
    Chess AI using minimax algorithm with alpha-beta pruning
    Equivalent to ChessAi.ts but using python-chess instead of chess.js
    """
    
    def __init__(self):
        self.color: Optional[chess.Color] = None
        self.ai_square_tables: Optional[PieceSquareTables] = None
        self.opponent_square_tables: Optional[PieceSquareTables] = None
        self.chess_game: chess.Board = chess.Board()
        self.prev_sum: int = 0
    
    def _black_start_init(self) -> None:
        """Initialize AI as black player"""
        self.ai_square_tables = self._reverse_square_tables_for_black()
        self.opponent_square_tables = copy.deepcopy(PIECE_SQUARE_TABLES)
    
    def _white_start_init(self) -> None:
        """Initialize AI as white player"""
        self.ai_square_tables = copy.deepcopy(PIECE_SQUARE_TABLES)
        self.opponent_square_tables = self._reverse_square_tables_for_black()
    
    def _reverse_square_tables_for_black(self) -> PieceSquareTables:
        """Reverse piece-square tables for black perspective"""
        cloned = copy.deepcopy(PIECE_SQUARE_TABLES)
        
        for piece_type in cloned:
            cloned[piece_type] = list(reversed(cloned[piece_type]))
        
        return cloned
    
    def _minimax(
        self,
        depth: int,
        board_sum: int,
        is_maximizing_player: bool,
        alpha: float,
        beta: float
    ) -> Tuple[Optional[chess.Move], int]:
        """
        Minimax algorithm with alpha-beta pruning
        Returns (best_move, evaluation_score)
        """
        moves = list(self.chess_game.legal_moves)
        
        if depth == 0 or len(moves) == 0:
            return None, board_sum
        
        best_move = None
        
        if is_maximizing_player:
            max_eval = float('-inf')
            
            for move in moves:
                # Make move
                self.chess_game.push(move)
                new_sum = self._evaluate_move(move, board_sum)
                
                # Recursive call
                _, child_value = self._minimax(
                    depth - 1,
                    new_sum,
                    False,
                    alpha,
                    beta
                )
                
                # Undo move
                self.chess_game.pop()
                
                if child_value > max_eval:
                    max_eval = child_value
                    best_move = move
                
                alpha = max(alpha, child_value)
                if beta <= alpha:
                    break  # Alpha-beta pruning
            
            return best_move, max_eval
        
        else:
            min_eval = float('inf')
            
            for move in moves:
                # Make move
                self.chess_game.push(move)
                new_sum = self._evaluate_move(move, board_sum)
                
                # Recursive call
                _, child_value = self._minimax(
                    depth - 1,
                    new_sum,
                    True,
                    alpha,
                    beta
                )
                
                # Undo move
                self.chess_game.pop()
                
                if child_value < min_eval:
                    min_eval = child_value
                    best_move = move
                
                beta = min(beta, child_value)
                if beta <= alpha:
                    break  # Alpha-beta pruning
            
            return best_move, min_eval
    
    def _evaluate_move(self, move: chess.Move, prev_sum: int) -> int:
        """
        Evaluate a chess move and return the new board evaluation
        Equivalent to evaluateBoard in TypeScript
        """
        new_sum = prev_sum
        
        # Get positions
        from_square = move.from_square
        to_square = move.to_square
        
        from_row, from_col = divmod(from_square, 8)
        to_row, to_col = divmod(to_square, 8)
        
        # Get moved piece
        moved_piece = self.chess_game.piece_at(from_square)
        if not moved_piece:
            return new_sum
        
        move_color = moved_piece.color
        piece_symbol = moved_piece.symbol().lower()
        
        # Convert to our piece notation
        piece_key = piece_symbol
        if piece_key == 'k' and self._is_end_game_king(prev_sum):
            piece_key = 'k_endGame'
        
        # Handle captures
        captured_piece = self.chess_game.piece_at(to_square)
        if captured_piece:
            captured_symbol = captured_piece.symbol().lower()
            
            if self._is_ai_color(move_color):
                new_sum += (
                    PIECE_WEIGHTS[captured_symbol] +
                    self._get_opponent_value_from_square_table(
                        captured_symbol, to_row, to_col
                    )
                )
            else:
                new_sum -= (
                    PIECE_WEIGHTS[captured_symbol] +
                    self._get_ai_value_from_square_table(
                        captured_symbol, to_row, to_col
                    )
                )
        
        # Handle promotion
        if move.promotion:
            promoted_piece = 'q'  # Always promote to queen for simplicity
            
            if self._is_ai_color(move_color):
                # Remove pawn value
                new_sum -= (
                    PIECE_WEIGHTS[piece_key] +
                    self._get_ai_value_from_square_table(piece_key, from_row, from_col)
                )
                # Add queen value
                new_sum += (
                    PIECE_WEIGHTS[promoted_piece] +
                    self._get_ai_value_from_square_table(promoted_piece, to_row, to_col)
                )
            else:
                # Remove pawn value from opponent
                new_sum += (
                    PIECE_WEIGHTS[piece_key] +
                    self._get_ai_value_from_square_table(piece_key, from_row, from_col)
                )
                # Subtract queen value from opponent
                new_sum -= (
                    PIECE_WEIGHTS[promoted_piece] +
                    self._get_ai_value_from_square_table(promoted_piece, to_row, to_col)
                )
        else:
            # Normal move - update position values
            if self._is_ai_color(move_color):
                new_sum -= self._get_ai_value_from_square_table(piece_key, from_row, from_col)
                new_sum += self._get_ai_value_from_square_table(piece_key, to_row, to_col)
            else:
                new_sum += self._get_ai_value_from_square_table(piece_key, from_row, from_col)
                new_sum -= self._get_ai_value_from_square_table(piece_key, to_row, to_col)
        
        return new_sum
    
    def _is_ai_color(self, color: chess.Color) -> bool:
        """Check if the given color is the AI's color"""
        return color == self.color
    
    def _is_end_game_king(self, prev_sum: int) -> bool:
        """Check if we're in endgame (use endgame king tables)"""
        return prev_sum < -1500
    
    def _get_opponent_value_from_square_table(
        self,
        piece: str,
        row: int,
        column: int
    ) -> int:
        """Get piece value from opponent's perspective"""
        if piece in self.opponent_square_tables:
            return self.opponent_square_tables[piece][row][column]
        return 0
    
    def _get_ai_value_from_square_table(
        self,
        piece: str,
        row: int,
        column: int
    ) -> int:
        """Get piece value from AI's perspective"""
        if piece in self.ai_square_tables:
            return self.ai_square_tables[piece][row][column]
        return 0
    
    # Public methods
    
    def is_white(self) -> bool:
        """Check if AI is playing as white"""
        return self.color == chess.WHITE
    
    def is_black(self) -> bool:
        """Check if AI is playing as black"""
        return self.color == chess.BLACK
    
    def init(self, color: chess.Color, fen: str) -> None:
        """
        Initialize the AI with color and board position
        Equivalent to init() in TypeScript
        """
        self.color = color
        self.chess_game.set_fen(fen)
        
        if self.is_black():
            self._black_start_init()
        else:
            self._white_start_init()
    
    def update_board_with_player_move(self, move: chess.Move) -> None:
        """
        Update internal board state with player's move
        Equivalent to updateBoardWithPlayerMove() in TypeScript
        """
        self.chess_game.push(move)
        self.prev_sum = self._evaluate_move(move, self.prev_sum)
    
    def update_chess_engine_with_promotion(
        self,
        move: Optional[chess.Move],
        square: chess.Square,
        piece_type: chess.PieceType,
        color: chess.Color
    ) -> None:
        """
        Update chess engine after promotion
        Equivalent to updateChessEngineWithPromotion() in TypeScript
        """
        if move:
            self.chess_game.push(move)
        
        # Remove piece at square and place promoted piece
        self.chess_game.remove_piece_at(square)
        self.chess_game.set_piece_at(square, chess.Piece(piece_type, color))
        
        # Reload to fix any inconsistencies (equivalent to chess.js bug workaround)
        fen = self.chess_game.fen()
        self.chess_game.set_fen(fen)
    
    def calc_ai_move(self) -> chess.Move:
        """
        Calculate the best AI move using minimax
        Equivalent to calcAiMove() in TypeScript
        """
        best_move, evaluation = self._minimax(
            depth=3,
            board_sum=self.prev_sum,
            is_maximizing_player=True,
            alpha=float('-inf'),
            beta=float('inf')
        )
        
        if best_move:
            self.prev_sum = evaluation
            self.chess_game.push(best_move)
            return best_move
        
        # Fallback to random move if no best move found
        legal_moves = list(self.chess_game.legal_moves)
        if legal_moves:
            import random
            move = random.choice(legal_moves)
            self.chess_game.push(move)
            return move
        
        raise ValueError("No legal moves available")