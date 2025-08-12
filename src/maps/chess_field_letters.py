"""
Chess field letters mapping
Maps column numbers to chess file letters
Equivalent to ChessFieldLetters.ts
"""

from typing import Dict

# Chess field letters mapping (number to letter)
# Equivalent to ChessFieldLetters in TypeScript
ChessFieldLetters: Dict[int, str] = {
    7: 'a',
    6: 'b',
    5: 'c',
    4: 'd',
    3: 'e',
    2: 'f',
    1: 'g',
    0: 'h',
}

def get_file_letter(column_number: int) -> str:
    """
    Get chess file letter from column number
    
    Args:
        column_number: Column number (0-7)
        
    Returns:
        Chess file letter (a-h)
        
    Raises:
        KeyError: If column_number is not valid
    """
    return ChessFieldLetters[column_number]

def is_valid_column(column_number: int) -> bool:
    """
    Check if column number is valid
    
    Args:
        column_number: Column number to check
        
    Returns:
        True if valid (0-7), False otherwise
    """
    return column_number in ChessFieldLetters

def get_all_files() -> list[str]:
    """
    Get all chess file letters in order
    
    Returns:
        List of file letters from a to h
    """
    return [ChessFieldLetters[i] for i in sorted(ChessFieldLetters.keys(), reverse=True)]