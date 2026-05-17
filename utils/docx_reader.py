"""
utils/docx_reader.py
Extracts text from Microsoft Word (.docx) files using python-docx.
"""

import os


def extract_text_from_docx(file_path: str) -> str:
    """
    Extract all paragraph text from a .docx file.

    Args:
        file_path: Absolute path to the .docx file.

    Returns:
        Extracted text as a single string.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"DOCX file not found: {file_path}")

    try:
        from docx import Document
    except ImportError:
        raise ImportError(
            "python-docx is required. Install it with:\n  pip install python-docx"
        )

    try:
        doc = Document(file_path)
        full_content = []

        # ── Extract Paragraphs ───────────────────────────────────────────────
        for para in doc.paragraphs:
            if para.text.strip():
                full_content.append(para.text)

        # ── Extract Tables ───────────────────────────────────────────────────
        for table in doc.tables:
            for row in table.rows:
                # Join cell text with tabs to simulate table structure
                row_text = "\t".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    full_content.append(row_text)

        text = "\n".join(full_content)

        if not text.strip():
            raise ValueError("The DOCX file appears to be empty or contains no readable text.")

        return text.strip()

    except Exception as e:
        raise ValueError(f"Failed to read DOCX file: {e}")
