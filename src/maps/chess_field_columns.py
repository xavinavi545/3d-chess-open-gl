"""
Chess field columns mapping
Maps chess file letters to column numbers
Equivalent to ChessFieldColumns.ts
"""

from typing import Dict

# Chess field columns mapping (letter to number)
# Equivalent to ChessFieldColumns in TypeScript
ChessFieldColumns: Dict[str, int] = {
    'a': 7,
    'b': 6,
    'c': 5,
    'd': 4,
    'e': 3,
    'f': 2,
    'g': 1,
    'h': 0,
}

def get_column_number(file_letter: str) -> int:
    """
    Get column number from chess file letter
    
    Args:
        file_letter: Chess file letter (a-h)
        
    Returns:
        Column number (0-7)
        
    Raises:
        KeyError: If file_letter is not valid
    """
    return ChessFieldColumns[file_letter.lower()]

def is_valid_file(file_letter: str) -> bool:
    """
    Check if file letter is valid
    
    Args:
        file_letter: Chess file letter to check
        
    Returns:
        True if valid, False otherwise
    """
    return file_letter.lower() in ChessFieldColumns