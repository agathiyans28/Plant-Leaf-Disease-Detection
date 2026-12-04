"""Uploaded image validation."""

from PIL import Image
import io
import logging
from typing import Tuple

logger = logging.getLogger(__name__)


class ImageValidator:
    """Validate image files."""

    ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "gif"}
    MAX_FILE_SIZE = 10 * 1024 * 1024
    MIN_DIMENSION = 32
    MAX_DIMENSION = 4096

    @staticmethod
    def validate_file(file_bytes: bytes, filename: str, max_size: int = MAX_FILE_SIZE) -> Tuple[bool, str]:
        """Validate file format, size, and dimensions."""
        if len(file_bytes) > max_size:
            return False, f"File size exceeds {max_size / 1024 / 1024:.1f}MB limit"

        ext = filename.rsplit(".", 1)[-1].lower()
        if ext not in ImageValidator.ALLOWED_EXTENSIONS:
            return False, f"File format not allowed. Use {', '.join(ImageValidator.ALLOWED_EXTENSIONS)}"

        try:
            img = Image.open(io.BytesIO(file_bytes))
            width, height = img.size

            if width < ImageValidator.MIN_DIMENSION or height < ImageValidator.MIN_DIMENSION:
                return False, f"Image dimensions must be at least {ImageValidator.MIN_DIMENSION}x{ImageValidator.MIN_DIMENSION}"

            if width > ImageValidator.MAX_DIMENSION or height > ImageValidator.MAX_DIMENSION:
                return False, f"Image dimensions must not exceed {ImageValidator.MAX_DIMENSION}x{ImageValidator.MAX_DIMENSION}"

            return True, "Valid"
        except Exception as e:
            return False, f"Invalid image file: {str(e)}"

    @staticmethod
    def is_valid_image(file_bytes: bytes, filename: str) -> bool:
        """Quick validation check."""
        valid, _ = ImageValidator.validate_file(file_bytes, filename)
        return valid
