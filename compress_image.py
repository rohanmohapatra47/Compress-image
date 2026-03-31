"""
Image compression and lossless WebP conversion utility.

Compresses images without any quality loss and converts them to the WebP format.
WebP lossless mode provides smaller file sizes while preserving pixel-perfect quality.
"""

from pathlib import Path
from PIL import Image


def compress_to_webp(
    input_path: str | Path,
    output_path: str | Path | None = None,
    compression_method: int = 6,
) -> Path:
    """
    Compress an image without quality loss and convert it to WebP format.

    Uses WebP lossless compression, which achieves smaller file sizes than
    most formats (PNG, BMP, TIFF) while preserving exact pixel data.

    Args:
        input_path: Path to the source image (supports PNG, JPEG, BMP, TIFF, etc.).
        output_path: Destination path for the output .webp file.
                     Defaults to the same directory as input with a .webp extension.
        compression_method: WebP compression effort (0 = fastest, 6 = smallest file).
                            Higher values trade CPU time for better compression ratios.
                            Defaults to 6 for maximum compression.

    Returns:
        Path to the saved WebP file.

    Raises:
        FileNotFoundError: If the input file does not exist.
        ValueError: If compression_method is not in the range [0, 6].
    """
    input_path = Path(input_path)
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    if not (0 <= compression_method <= 6):
        raise ValueError(f"compression_method must be between 0 and 6, got {compression_method}")

    if output_path is None:
        output_path = input_path.with_suffix(".webp")
    output_path = Path(output_path)

    with Image.open(input_path) as img:
        # Preserve transparency (RGBA) if present, otherwise use RGB
        if img.mode in ("RGBA", "LA"):
            img_converted = img.convert("RGBA")
        elif img.mode == "P":
            # Palette images may have transparency
            img_converted = img.convert("RGBA" if "transparency" in img.info else "RGB")
        else:
            img_converted = img.convert("RGB")

        img_converted.save(
            output_path,
            format="WEBP",
            lossless=True,       # Zero quality loss — exact pixel preservation
            method=compression_method,
        )

    return output_path


def batch_compress_to_webp(
    input_dir: str | Path,
    output_dir: str | Path | None = None,
    extensions: tuple[str, ...] = (".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".tif"),
    compression_method: int = 6,
) -> list[Path]:
    """
    Compress all images in a directory without quality loss and convert to WebP.

    Args:
        input_dir: Directory containing source images.
        output_dir: Directory for output WebP files.
                    Defaults to the same directory as input_dir.
        extensions: Tuple of file extensions to process (case-insensitive).
        compression_method: WebP compression effort (0–6). Defaults to 6.

    Returns:
        List of paths to the saved WebP files.

    Raises:
        NotADirectoryError: If input_dir is not a valid directory.
    """
    input_dir = Path(input_dir)
    if not input_dir.is_dir():
        raise NotADirectoryError(f"Not a directory: {input_dir}")

    if output_dir is None:
        output_dir = input_dir
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    results: list[Path] = []
    lower_extensions = {ext.lower() for ext in extensions}

    for file in input_dir.iterdir():
        if file.suffix.lower() in lower_extensions:
            dest = output_dir / file.with_suffix(".webp").name
            saved = compress_to_webp(file, dest, compression_method=compression_method)
            results.append(saved)

    return results
