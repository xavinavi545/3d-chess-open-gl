# src/constants/piece_icons.py
from __future__ import annotations
from typing import Dict, Tuple
import chess

# Unicode glyphs
WHITE_ICONS: Dict[str, str] = {
    "k": "♔",
    "q": "♕",
    "r": "♖",
    "b": "♗",
    "n": "♘",
    "p": "♙",
}

BLACK_ICONS: Dict[str, str] = {
    "k": "♚",
    "q": "♛",
    "r": "♜",
    "b": "♝",
    "n": "♞",
    "p": "♟",
}

# HTML fallbacks (optional)
WHITE_ICONS_HTML: Dict[str, str] = {
    "k": "&#9812;",
    "q": "&#9813;",
    "r": "&#9814;",
    "b": "&#9815;",
    "n": "&#9816;",
    "p": "&#9817;",
}
BLACK_ICONS_HTML: Dict[str, str] = {
    "k": "&#9818;",
    "q": "&#9819;",
    "r": "&#9820;",
    "b": "&#9821;",
    "n": "&#9822;",
    "p": "&#9823;",
}

# Map python-chess piece type -> letter we use above
_PTYPE_TO_LETTER: Dict[int, str] = {
    chess.KING:   "k",
    chess.QUEEN:  "q",
    chess.ROOK:   "r",
    chess.BISHOP: "b",
    chess.KNIGHT: "n",
    chess.PAWN:   "p",
}

def icon_for(ptype: int, color: chess.Color, html: bool = False) -> str:
    """
    Return a single-character icon for the given piece type & color.
    ptype: chess.PieceType (e.g., chess.PAWN)
    color: chess.WHITE / chess.BLACK (bools)
    html : if True, returns HTML entity version
    """
    letter = _PTYPE_TO_LETTER.get(int(ptype), "p")
    if html:
        return (WHITE_ICONS_HTML if color == chess.WHITE else BLACK_ICONS_HTML)[letter]
    return (WHITE_ICONS if color == chess.WHITE else BLACK_ICONS)[letter]

# Convenience dict that your scene can index as PIECE_ICONS[(ptype, color)]
PIECE_ICONS: Dict[Tuple[int, chess.Color], str] = {}
for ptype, letter in _PTYPE_TO_LETTER.items():
    PIECE_ICONS[(ptype, chess.WHITE)] = WHITE_ICONS[letter]
    PIECE_ICONS[(ptype, chess.BLACK)] = BLACK_ICONS[letter]

# Optional HTML variant if you ever need it
PIECE_ICONS_HTML: Dict[Tuple[int, chess.Color], str] = {}
for ptype, letter in _PTYPE_TO_LETTER.items():
    PIECE_ICONS_HTML[(ptype, chess.WHITE)] = WHITE_ICONS_HTML[letter]
    PIECE_ICONS_HTML[(ptype, chess.BLACK)] = BLACK_ICONS_HTML[letter]

__all__ = [
    "WHITE_ICONS", "BLACK_ICONS",
    "WHITE_ICONS_HTML", "BLACK_ICONS_HTML",
    "PIECE_ICONS", "PIECE_ICONS_HTML",
    "icon_for",
]
