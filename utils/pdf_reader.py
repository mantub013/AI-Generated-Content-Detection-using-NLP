"""
utils/pdf_reader.py
Extracts text from PDF files using pdfplumber (primary) with PyPDF2 fallback.
"""

import os


def extract_text_from_pdf(file_path: str) -> str:
    """
    Extract all text from a PDF file.

    Args:
        file_path: Absolute path to the PDF file.

    Returns:
        Extracted text as a single string, or raises ValueError on failure.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"PDF file not found: {file_path}")

    text = ""

    # ── Primary: pdfplumber ──────────────────────────────────────────────────
    try:
        import pdfplumber

        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                # ── Robust Extraction ────────────────────────────────────────
                # x_tolerance=2 helps prevent merging text from adjacent columns
                # y_tolerance=2 helps maintain line integrity in tables.
                page_text = page.extract_text(x_tolerance=2, y_tolerance=2)
                
                if page_text and page_text.strip():
                    text += page_text + "\n"
                else:
                    # Fallback for pages where extract_text might miss content 
                    # but tables are detectable.
                    tables = page.extract_tables()
                    for table in tables:
                        for row in table:
                            row_text = "  ".join(str(cell).strip() for cell in row if cell is not None)
                            if row_text:
                                text += row_text + "\n"

        if text.strip():
            return text.strip()

    except ImportError:
        pass  # Fall through to PyPDF2
    except Exception:
        pass  # Fall through to PyPDF2

    # ── Fallback: PyPDF2 ─────────────────────────────────────────────────────
    try:
        import PyPDF2

        with open(file_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"

        if text.strip():
            return text.strip()

    except ImportError:
        raise ImportError(
            "No PDF library found. Install pdfplumber or PyPDF2:\n"
            "  pip install pdfplumber"
        )
    except Exception as e:
        raise ValueError(f"Failed to read PDF: {e}")

    raise ValueError("Could not extract any text from the PDF. It may be scanned/image-based.")
