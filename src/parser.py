import os
import io
import logging
from PIL import Image
import fitz  # PyMuPDF

logger = logging.getLogger(__name__)

def parse_file(file_content: bytes, filename: str) -> dict:
    """
    Reads a file (PDF or image) and returns extracted text and confidence.
    Gracefully falls back to simple placeholders if things fail.
    Returns: {"text": str, "confidence": float}
    """
    ext = os.path.splitext(filename)[1].lower()
    text = ""
    confidence = 0.0
    
    try:
        if ext == '.pdf':
            doc = fitz.open(stream=file_content, filetype="pdf")
            extracted_texts = []
            for page in doc:
                page_text = page.get_text("text") or ""
                extracted_texts.append(page_text)
            text = "\n".join(extracted_texts).strip()
            
            # Simple heuristic: if we got substantial text, confidence is high.
            # If not, it means the PDF might be a scanned image and we need OCR (if available).
            if len(text) > 50:
                confidence = 0.95
            else:
                # Mock OCR fallback for MVP
                text = f"[OCR representation of scanned PDF: {filename}] (Mocked Text for demo capabilities)"
                confidence = 0.60
                
        elif ext in ['.png', '.jpg', '.jpeg']:
            # Mock OCR fallback for images
            text = f"[OCR extracted text from Image: {filename}] (Mocked Text for Demo)"
            confidence = 0.70
            
    except Exception as e:
        logger.error(f"Error parsing file {filename}: {e}")
        text = f"Error extracting text: {e}"
        confidence = 0.0

    return {
        "text": text,
        "confidence": confidence
    }
