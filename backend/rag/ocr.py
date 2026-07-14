from __future__ import annotations

from pathlib import Path

from core.logging_config import get_logger

logger = get_logger(__name__)

_MIN_CHARS_PER_PAGE_BEFORE_OCR = 40

def looks_like_scanned(extracted_text: str, page_count: int) -> bool:
    if page_count <= 0:
        return False
    avg_chars = len(extracted_text) / page_count
    return avg_chars < _MIN_CHARS_PER_PAGE_BEFORE_OCR

def ocr_pdf(file_path: Path) -> str:

    try:
        from pdf2image import convert_from_path
        import pytesseract
    except ImportError as exc:
        raise RuntimeError(
            "OCR dependencies not installed. Add pdf2image + pytesseract to "
            "requirements.txt and tesseract-ocr + poppler-utils to the "
            "Dockerfile/host."
        ) from exc

    logger.info("ocr_started", extra={"file_name": file_path.name})
    pages = convert_from_path(str(file_path), dpi=300)
    texts = []
    for i, page in enumerate(pages):
        text = pytesseract.image_to_string(page)
        texts.append(text)
    logger.info("ocr_completed", extra={"file_name": file_path.name, "pages": len(pages)})
    return "\n\n".join(texts)

def ocr_image(file_path: Path) -> str:

    try:
        from PIL import Image
        import pytesseract
    except ImportError as exc:
        raise RuntimeError("OCR dependencies not installed (pillow, pytesseract).") from exc

    image = Image.open(file_path)
    return pytesseract.image_to_string(image)
