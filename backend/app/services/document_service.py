import io

from PIL import Image

from backend.app.config import settings

MAX_PIXELS = 25_000_000


def extract_document(filename: str, content: bytes) -> tuple[str, str]:
    suffix = filename.rsplit(".", 1)[-1].lower()
    if suffix == "pdf":
        if b"%PDF-" not in content[:1024]:
            raise ValueError("The file does not appear to be a valid PDF.")
        try:
            import pymupdf
        except ImportError:
            return "", "PDF text extraction is unavailable. Install PyMuPDF to process PDF files."
        try:
            with pymupdf.open(stream=content, filetype="pdf") as pdf:
                return "\n".join(page.get_text() for page in pdf), "PDF text extraction complete."
        except Exception as exc:
            raise ValueError("This PDF could not be read. Check that the file is valid.") from exc
    try:
        image = Image.open(io.BytesIO(content))
        if image.width * image.height > MAX_PIXELS:
            raise ValueError("Image dimensions exceed the safe processing limit.")
        image.verify()
    except (OSError, ValueError) as exc:
        raise ValueError(str(exc) or "The image file is invalid.") from exc
    try:
        import pytesseract
        if settings.tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = settings.tesseract_cmd
        image = Image.open(io.BytesIO(content))
        return pytesseract.image_to_string(image, lang=settings.ocr_language), "OCR text extracted locally. Review it for mistakes."
    except ImportError:
        return "", "Image accepted, but OCR is unavailable. Install Tesseract and pytesseract to extract text."
    except Exception:
        return "", "OCR could not run. Confirm Tesseract is installed and available locally."
