"""
Chess utility functions for Chess 3D OpenGL
Equivalent to chess.ts but adapted for Python/OpenGL
"""

import chess
import numpy as np
from typing import Union, Dict, Any, Tuple
from ..maps.chess_field_letters import ChessFieldLetters
from ..maps.chess_field_columns import ChessFieldColumns


def is_piece(obj: Any) -> bool:
    """
    Check if object is a chess piece
    Equivalent to isPiece() in TypeScript
    
    Args:
        obj: Object to check
        
    Returns:
        True if object is a Piece, False otherwise
    """
    return hasattr(obj, 'chess_position') and hasattr(obj, 'color')


def is_promotion_result(result: Union[int, bool, Dict[str, Any]]) -> bool:
    """
    Check if result is a promotion result
    Equivalent to isPromotionResult() in TypeScript
    
    Args:
        result: Result to check
        
    Returns:
        True if result is PromotionResult, False otherwise
    """
    return (isinstance(result, dict) and 
            'promoted_piece' in result and 
            result['promoted_piece'] is not None)


def get_chess_notation(chess_position: Union[Dict[str, int], Any]) -> str:
    """
    Convert chess position to algebraic notation
    Equivalent to getChessNotation() in TypeScript
    
    Args:
        chess_position: Chess position with row and column (dict or object)
        
    Returns:
        Chess notation string (e.g., 'e4')
    """
    if hasattr(chess_position, 'row') and hasattr(chess_position, 'column'):
        row = chess_position.row
        column = chess_position.column
    elif isinstance(chess_position, dict):
        row = chess_position.get('row', 0)
        column = chess_position.get('column', 0)
    else:
        raise ValueError("Invalid chess position format")
    
    if column not in ChessFieldLetters:
        raise ValueError(f"Invalid column: {column}")
    
    letter = ChessFieldLetters[column]
    return f"{letter}{row + 1}"


def get_matrix_position(chess_notation: str) -> Dict[str, int]:
    """
    Convert chess notation to matrix position
    Equivalent to getMatrixPosition() in TypeScript
    
    Args:
        chess_notation: Chess notation (e.g., 'e4')
        
    Returns:
        Dictionary with row and column
        
    Raises:
        ValueError: If notation is invalid
    """
    if len(chess_notation) != 2:
        raise ValueError("Chess notation must be exactly 2 characters")
    
    letter = chess_notation[0].lower()
    row_str = chess_notation[1]
    
    if letter not in ChessFieldColumns:
        raise ValueError(f"Invalid file letter: {letter}")
    
    try:
        row = int(row_str) - 1
    except ValueError:
        raise ValueError(f"Invalid rank number: {row_str}")
    
    if row < 0 or row > 7:
        raise ValueError(f"Rank must be 1-8, got: {row + 1}")
    
    column = ChessFieldColumns[letter]
    
    return {'row': row, 'column': column}


def is_promotion_move(move: chess.Move) -> bool:
    """
    Check if move is a promotion move
    Equivalent to isPromotionFlag() in TypeScript but using python-chess
    
    Args:
        move: Chess move to check
        
    Returns:
        True if move includes promotion, False otherwise
    """
    return move.promotion is not None


def get_opposite_color(color: chess.Color) -> chess.Color:
    """
    Get opposite chess color
    Equivalent to getOppositeColor() in TypeScript
    
    Args:
        color: Chess color (True for White, False for Black)
        
    Returns:
        Opposite color
    """
    return not color


def convert_three_vector(vector: Union[np.ndarray, Tuple[float, float, float], Dict[str, float]]) -> np.ndarray:
    """
    Convert Three.js-style vector to numpy array for physics engine
    Equivalent to convertThreeVector() in TypeScript
    
    Args:
        vector: Vector in various formats (numpy array, tuple, dict with x,y,z)
        
    Returns:
        numpy array with [x, y, z] coordinates
    """
    if isinstance(vector, np.ndarray):
        return vector.copy()
    elif isinstance(vector, (tuple, list)):
        return np.array(vector, dtype=float)
    elif isinstance(vector, dict):
        return np.array([
            vector.get('x', 0.0),
            vector.get('y', 0.0), 
            vector.get('z', 0.0)
        ], dtype=float)
    elif hasattr(vector, 'x') and hasattr(vector, 'y') and hasattr(vector, 'z'):
        # Object with x, y, z attributes
        return np.array([vector.x, vector.y, vector.z], dtype=float)
    else:
        raise ValueError(f"Cannot convert vector of type {type(vector)}")


# Additional utility functions for chess logic

def square_to_position(square: chess.Square) -> Dict[str, int]:
    """
    Convert python-chess square to position dictionary
    
    Args:
        square: Chess square (0-63)
        
    Returns:
        Dictionary with row and column
    """
    row = chess.square_rank(square)
    column = chess.square_file(square)
    return {'row': row, 'column': column}


def position_to_square(row: int, column: int) -> chess.Square:
    """
    Convert position to python-chess square
    
    Args:
        row: Row (0-7)
        column: Column (0-7)
        
    Returns:
        Chess square (0-63)
    """
    return chess.square(column, row)


def is_valid_position(row: int, column: int) -> bool:
    """
    Check if position is valid on chess board
    
    Args:
        row: Row to check
        column: Column to check
        
    Returns:
        True if position is valid (0-7 for both), False otherwise
    """
    return 0 <= row <= 7 and 0 <= column <= 7


def get_piece_symbol(piece_type: chess.PieceType, color: chess.Color) -> str:
    """
    Get piece symbol for display
    
    Args:
        piece_type: Type of piece
        color: Color of piece
        
    Returns:
        Single character symbol (uppercase for white, lowercase for black)
    """
    symbols = {
        chess.PAWN: 'p',
        chess.ROOK: 'r', 
        chess.KNIGHT: 'n',
        chess.BISHOP: 'b',
        chess.QUEEN: 'q',
        chess.KING: 'k'
    }
    
    symbol = symbols.get(piece_type, '?')
    return symbol.upper() if color == chess.WHITE else symbol


def vector_to_world_position(vector: np.ndarray, board_offset: Tuple[float, float, float] = (0, 0, 0)) -> np.ndarray:
    """
    Convert chess board vector to world position
    
    Args:
        vector: Local vector relative to board
        board_offset: Board position offset in world coordinates
        
    Returns:
        World position as numpy array
    """
    world_pos = vector.copy()
    world_pos[0] += board_offset[0]
    world_pos[1] += board_offset[1] 
    world_pos[2] += board_offset[2]
    return world_pos


def world_position_to_chess_square(world_pos: np.ndarray, board_size: float = 8.0) -> Tuple[int, int]:
    """
    Convert world position to chess square coordinates
    
    Args:
        world_pos: World position
        board_size: Size of the chess board in world units
        
    Returns:
        Tuple of (row, column) chess coordinates
    """
    # Assuming board is centered at origin
    square_size = board_size / 8.0
    
    # Convert world coordinates to board coordinates (0-8)
    board_x = (world_pos[0] + board_size / 2) / square_size
    board_z = (world_pos[2] + board_size / 2) / square_size
    
    # Convert to chess coordinates (0-7)
    column = int(np.clip(board_x, 0, 7))
    row = int(np.clip(board_z, 0, 7))
    
    return (row, column)