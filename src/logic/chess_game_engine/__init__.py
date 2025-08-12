"""
Chess Game Engine module for Chess 3D OpenGL
Handles game logic, AI integration, and piece movement
"""

from .chess_game_engine import ChessGameEngine
from .types import (
    ActionResult, MoveResult, PromotionResult, PromotionPayload,
    AiMoveCallback, OnEndGame, OnPromotion,
)

__all__ = [
    'ChessGameEngine', 'ActionResult', 'MoveResult', 'PromotionResult',
    'PromotionPayload', 'AiMoveCallback', 'OnEndGame', 'OnPromotion'
]