"""
Logic module for Chess 3D OpenGL
Core game logic, AI, interfaces, and data management (local-only).
"""

# AI and game engine
from .chess_ai.chess_ai import ChessAi
from .chess_game_engine.chess_game_engine import ChessGameEngine
from .chess_game_engine.types import (
    ActionResult, MoveResult, PromotionResult, PromotionPayload,
    AiMoveCallback, OnEndGame, OnPromotion, ChessPosition,
)

# Game interface and loading
from .game_interface.game_interface import GameInterface
from .loading_manager.loading_manager import CustomLoadingManager

# Pieces management
from .pieces_container.pieces_container import PiecesContainer
from .pieces_container.types import Pieces, PieceSet, PromotablePieces

__all__ = [
    # AI and Engine
    "ChessAi", "ChessGameEngine",

    # Types
    "ActionResult", "MoveResult", "PromotionResult", "PromotionPayload",
    "AiMoveCallback", "OnEndGame", "OnPromotion", "ChessPosition",

    # Interface and Loading
    "GameInterface", "CustomLoadingManager",

    # Pieces
    "PiecesContainer", "Pieces", "PieceSet", "PromotablePieces",
]
