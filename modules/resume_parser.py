"""
Resume Parser Module for ROBI AI Assistant.
Extracts text from PDF, DOCX, and TXT files cleanly with error handling.
"""
import io
import re
from typing import Tuple

try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

try:
    import docx
except ImportError:
    docx = None


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract text from PDF using pypdf."""
    if not PdfReader:
        raise ImportError("pypdf is not installed. Please run: pip install pypdf")
    
    text = ""
    try:
        reader = PdfReader(io.BytesIO(file_bytes))
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    except Exception as e:
        text = f"Error reading PDF: {str(e)}"
    return text.strip()


def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extract text from DOCX using python-docx."""
    if not docx:
        raise ImportError("python-docx is not installed. Please run: pip install python-docx")
    
    text = ""
    try:
        doc = docx.Document(io.BytesIO(file_bytes))
        for para in doc.paragraphs:
            if para.text.strip():
                text += para.text + "\n"
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        text += cell.text + " "
                text += "\n"
    except Exception as e:
        text = f"Error reading DOCX: {str(e)}"
    return text.strip()


def extract_text_from_txt(file_bytes: bytes) -> str:
    """Extract text from TXT with multiple encoding attempts."""
    for encoding in ['utf-8', 'latin-1', 'cp1252']:
        try:
            return file_bytes.decode(encoding).strip()
        except UnicodeDecodeError:
            continue
    return file_bytes.decode('utf-8', errors='ignore').strip()


def extract_text_from_file(filename: str, file_bytes: bytes) -> str:
    """Detect file type and extract clean plain text."""
    lower_name = filename.lower()
    if lower_name.endswith('.pdf'):
        return extract_text_from_pdf(file_bytes)
    elif lower_name.endswith('.docx'):
        return extract_text_from_docx(file_bytes)
    elif lower_name.endswith('.txt'):
        return extract_text_from_txt(file_bytes)
    else:
        # Fallback to text decode
        return extract_text_from_txt(file_bytes)


def extract_candidate_name(text: str, fallback_filename: str) -> str:
    """Heuristic to detect the candidate's name from resume header."""
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    for line in lines[:3]:
        cleaned = re.sub(r'^[#*_\-\s]+', '', line).strip()
        # Heuristic: name usually 3-35 chars, mostly alpha words, no email or url
        if 3 <= len(cleaned) <= 35 and not any(term in cleaned.lower() for term in ['resume', 'curriculum', 'vitae', '@', 'http', 'phone', 'email', 'page']):
            # Verify words look like names
            words = cleaned.split()
            if 1 <= len(words) <= 4 and all(w.replace('.', '').isalpha() for w in words):
                return cleaned
    # Fallback to sanitized filename
    clean_name = re.sub(r'\.[^/.]+$', '', fallback_filename)
    clean_name = re.sub(r'[_\-]+', ' ', clean_name)
    return clean_name.title()
