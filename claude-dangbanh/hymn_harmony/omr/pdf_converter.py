"""PDF to image conversion for OMR processing."""

from pathlib import Path
from typing import List, Optional
import tempfile


class PDFConverter:
    """Convert PDF sheet music to images for OMR processing."""

    def __init__(self, dpi: int = 300):
        """
        Initialize PDF converter.

        Args:
            dpi: Resolution for image conversion (higher = better quality but slower)
        """
        self.dpi = dpi

    def convert(
        self,
        pdf_path: Path | str,
        output_dir: Optional[Path | str] = None,
        fmt: str = "png",
    ) -> List[Path]:
        """
        Convert PDF pages to images.

        Args:
            pdf_path: Path to input PDF file
            output_dir: Directory to save images (temp dir if None)
            fmt: Output image format (png, jpg)

        Returns:
            List of paths to generated image files
        """
        try:
            from pdf2image import convert_from_path
        except ImportError:
            raise ImportError(
                "pdf2image is required. Install with: pip install pdf2image\n"
                "Also requires poppler: brew install poppler (macOS)"
            )

        pdf_path = Path(pdf_path)
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF not found: {pdf_path}")

        # Create output directory
        if output_dir is None:
            output_dir = Path(tempfile.mkdtemp(prefix="hymn_harmony_"))
        else:
            output_dir = Path(output_dir)
            output_dir.mkdir(parents=True, exist_ok=True)

        # Convert PDF to images
        images = convert_from_path(
            pdf_path,
            dpi=self.dpi,
            fmt=fmt,
        )

        # Save images
        output_paths = []
        stem = pdf_path.stem
        for i, image in enumerate(images):
            output_path = output_dir / f"{stem}_page_{i + 1}.{fmt}"
            image.save(output_path, fmt.upper())
            output_paths.append(output_path)

        return output_paths

    def convert_single_page(
        self,
        pdf_path: Path | str,
        page_num: int = 1,
    ) -> "Image":
        """
        Convert a single PDF page to PIL Image.

        Args:
            pdf_path: Path to input PDF file
            page_num: Page number (1-indexed)

        Returns:
            PIL Image object
        """
        try:
            from pdf2image import convert_from_path
        except ImportError:
            raise ImportError("pdf2image is required. Install with: pip install pdf2image")

        pdf_path = Path(pdf_path)
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF not found: {pdf_path}")

        images = convert_from_path(
            pdf_path,
            dpi=self.dpi,
            first_page=page_num,
            last_page=page_num,
        )

        if not images:
            raise ValueError(f"Could not extract page {page_num} from PDF")

        return images[0]
