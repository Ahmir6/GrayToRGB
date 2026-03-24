from __future__ import annotations

from pathlib import Path
from typing import Iterable

from PIL import Image, ImageChops, ImageFilter, ImageOps

SUPPORTED_FORMATS = {".png", ".jpg", ".jpeg", ".bmp"}


def load_image(path: str) -> Image.Image | None:
    """Load an image file and normalize it to grayscale."""
    image = load_asset_image(path)
    if image is None:
        return None
    return image.convert("L")


def load_asset_image(path: str) -> Image.Image | None:
    """Load an image file while preserving its original channels."""
    image_path = Path(path)
    if image_path.suffix.lower() not in SUPPORTED_FORMATS or not image_path.exists():
        return None

    try:
        with Image.open(image_path) as image:
            return image.copy()
    except OSError:
        return None


def validate_dimensions(images: Iterable[Image.Image]) -> tuple[bool, str | None]:
    """Check whether all images share the same dimensions."""
    image_list = list(images)
    if len(image_list) < 2:
        return True, None

    first_size = image_list[0].size
    for index, image in enumerate(image_list[1:], start=2):
        if image.size != first_size:
            return False, f"图片尺寸不一致：图片1={first_size}，图片{index}={image.size}"

    return True, None


def combine_channels(
    gray_r: Image.Image,
    gray_g: Image.Image,
    gray_b: Image.Image,
) -> Image.Image:
    """Combine three grayscale images into one RGB image."""
    is_valid, error = validate_dimensions([gray_r, gray_g, gray_b])
    if not is_valid:
        raise ValueError(error or "图片尺寸不一致")

    return Image.merge(
        "RGB",
        (gray_r.convert("L"), gray_g.convert("L"), gray_b.convert("L")),
    )


def create_thumbnail(
    image: Image.Image,
    size: tuple[int, int] = (100, 100),
) -> Image.Image:
    """Create a thumbnail that keeps the original aspect ratio."""
    thumbnail = image.copy()
    thumbnail.thumbnail(size, Image.Resampling.LANCZOS)
    return thumbnail


def generate_ambient_occlusion(
    height_image: Image.Image,
    radius: int = 18,
    strength: float = 1.6,
    invert_height: bool = False,
) -> Image.Image:
    """Generate a cavity-style AO map from a grayscale height image."""
    if radius < 1:
        raise ValueError("AO 半径必须大于等于 1")
    if strength <= 0:
        raise ValueError("AO 强度必须大于 0")

    base = height_image.convert("L")
    if invert_height:
        base = ImageOps.invert(base)

    sample_radii = sorted({max(1, radius // 2), radius, radius * 2})
    weights = (0.55, 0.3, 0.15)

    occlusion = Image.new("L", base.size, color=0)
    for blur_radius, weight in zip(sample_radii, weights):
        blurred = base.filter(ImageFilter.GaussianBlur(blur_radius))
        cavity = ImageChops.subtract(blurred, base)
        weighted = cavity.point(lambda value, factor=weight: int(value * factor))
        occlusion = ImageChops.add(occlusion, weighted)

    broad_shadow = ImageOps.invert(base).filter(ImageFilter.GaussianBlur(radius * 1.5))
    broad_shadow = broad_shadow.point(lambda value: int(value * 0.12))
    occlusion = ImageChops.add(occlusion, broad_shadow)
    occlusion = occlusion.filter(ImageFilter.GaussianBlur(max(1, radius // 3)))
    occlusion = occlusion.point(lambda value, factor=strength: max(0, min(255, int(value * factor))))

    return ImageOps.invert(occlusion)


def split_rgb_channels(image: Image.Image) -> dict[str, Image.Image]:
    """Split an RGB-like image into grayscale channel images."""
    rgb_image = image.convert("RGB")
    red, green, blue = rgb_image.split()
    return {"R": red, "G": green, "B": blue}
