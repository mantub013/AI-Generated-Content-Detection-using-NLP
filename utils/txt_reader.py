"""
utils/txt_reader.py
Reads plain text (.txt) files with automatic encoding detection.
"""

import os


def extract_text_from_txt(file_path: str) -> str:
    """
    Read a plain text file, trying multiple encodings.

    Args:
        file_path: Absolute path to the .txt file.

    Returns:
        File contents as a string.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"TXT file not found: {file_path}")

    encodings = ["utf-8", "latin-1", "cp1252", "ascii"]

    for enc in encodings:
        try:
            with open(file_path, "r", encoding=enc) as f:
                text = f.read()
            if text.strip():
                return text.strip()
        except (UnicodeDecodeError, UnicodeError):
            continue
        except Exception as e:
            raise ValueError(f"Failed to read TXT file: {e}")

    raise ValueError("Could not decode the text file with any supported encoding.")
