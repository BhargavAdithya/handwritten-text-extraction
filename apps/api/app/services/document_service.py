"""
Converts uploaded PDFs/images into a list of page images (PNG bytes) at a
consistent DPI, so downstream vision calls always work with images regardless
of whether the source was a PDF or a single image file.
"""
import io
import fitz  # PyMuPDF
from PIL import Image

from app.core.exceptions import InvalidFileError

RENDER_DPI = 200


def file_to_page_images(file_bytes: bytes, filename: str) -> list[bytes]:
    """Returns a list of PNG-encoded page images, one per page."""
    lower = filename.lower()

    if lower.endswith(".pdf"):
        return _pdf_to_images(file_bytes)
    elif lower.endswith((".png", ".jpg", ".jpeg")):
        return [_normalize_image(file_bytes)]
    else:
        raise InvalidFileError(f"Unsupported file type: {filename}")


def _pdf_to_images(pdf_bytes: bytes) -> list[bytes]:
    try:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    except Exception as e:
        raise InvalidFileError(f"Could not read PDF file: {e}")

    if doc.page_count == 0:
        raise InvalidFileError("PDF has no pages.")

    zoom = RENDER_DPI / 72  # PDF default is 72 DPI
    matrix = fitz.Matrix(zoom, zoom)

    images: list[bytes] = []
    for page in doc:
        pix = page.get_pixmap(matrix=matrix)
        images.append(pix.tobytes("png"))
    doc.close()
    return images


def _normalize_image(image_bytes: bytes) -> bytes:
    try:
        img = Image.open(io.BytesIO(image_bytes))
        img = img.convert("RGB")
    except Exception as e:
        raise InvalidFileError(f"Could not read image file: {e}")

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def get_image_dimensions(image_bytes: bytes) -> tuple[int, int]:
    img = Image.open(io.BytesIO(image_bytes))
    return img.width, img.height