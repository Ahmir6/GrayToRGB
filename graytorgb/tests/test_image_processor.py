from pathlib import Path
import shutil
import uuid

from PIL import Image

from graytorgb.image_processor import (
    combine_channels,
    create_thumbnail,
    generate_ambient_occlusion,
    load_asset_image,
    load_image,
    split_rgb_channels,
    validate_dimensions,
)


TMP_ROOT = Path(__file__).parent / '_runtime_tmp'


def _make_case_dir() -> Path:
    case_dir = TMP_ROOT / uuid.uuid4().hex
    case_dir.mkdir(parents=True, exist_ok=True)
    return case_dir


def _save_image(path: Path, mode: str, color) -> Path:
    image = Image.new(mode, (100, 100), color=color)
    image.save(path)
    return path


def test_load_image_png_returns_grayscale_image() -> None:
    case_dir = _make_case_dir()
    try:
        path = _save_image(case_dir / 'gray.png', 'L', 128)

        image = load_image(str(path))

        assert image is not None
        assert image.mode == 'L'
        assert image.size == (100, 100)
    finally:
        shutil.rmtree(case_dir, ignore_errors=True)


def test_load_image_returns_none_for_missing_file() -> None:
    case_dir = _make_case_dir()
    try:
        image = load_image(str(case_dir / 'missing.png'))

        assert image is None
    finally:
        shutil.rmtree(case_dir, ignore_errors=True)


def test_load_image_converts_color_image_to_grayscale() -> None:
    case_dir = _make_case_dir()
    try:
        path = _save_image(case_dir / 'color.png', 'RGB', (255, 0, 0))

        image = load_image(str(path))

        assert image is not None
        assert image.mode == 'L'
    finally:
        shutil.rmtree(case_dir, ignore_errors=True)


def test_load_asset_image_preserves_color_mode() -> None:
    case_dir = _make_case_dir()
    try:
        path = _save_image(case_dir / 'color.png', 'RGB', (10, 20, 30))

        image = load_asset_image(str(path))

        assert image is not None
        assert image.mode == 'RGB'
        assert image.getpixel((0, 0)) == (10, 20, 30)
    finally:
        shutil.rmtree(case_dir, ignore_errors=True)


def test_validate_dimensions_returns_success_for_same_size_images() -> None:
    images = [
        Image.new('L', (100, 100)),
        Image.new('L', (100, 100)),
        Image.new('L', (100, 100)),
    ]

    is_valid, error = validate_dimensions(images)

    assert is_valid is True
    assert error is None


def test_validate_dimensions_returns_error_for_different_sizes() -> None:
    images = [
        Image.new('L', (100, 100)),
        Image.new('L', (200, 200)),
        Image.new('L', (100, 100)),
    ]

    is_valid, error = validate_dimensions(images)

    assert is_valid is False
    assert error is not None
    assert '尺寸不一致' in error


def test_validate_dimensions_allows_single_image() -> None:
    is_valid, error = validate_dimensions([Image.new('L', (100, 100))])

    assert is_valid is True
    assert error is None


def test_combine_channels_merges_three_grayscale_images() -> None:
    red = Image.new('L', (50, 50), color=255)
    green = Image.new('L', (50, 50), color=128)
    blue = Image.new('L', (50, 50), color=0)

    result = combine_channels(red, green, blue)

    assert result.mode == 'RGB'
    assert result.size == (50, 50)
    assert result.getpixel((0, 0)) == (255, 128, 0)


def test_combine_channels_raises_for_size_mismatch() -> None:
    red = Image.new('L', (50, 50))
    green = Image.new('L', (100, 100))
    blue = Image.new('L', (50, 50))

    try:
        combine_channels(red, green, blue)
    except ValueError as error:
        assert '尺寸不一致' in str(error)
    else:
        raise AssertionError('combine_channels should raise ValueError')


def test_create_thumbnail_preserves_aspect_ratio() -> None:
    image = Image.new('L', (500, 400))

    thumbnail = create_thumbnail(image, size=(100, 100))

    assert thumbnail.width <= 100
    assert thumbnail.height <= 100
    assert abs(thumbnail.width / thumbnail.height - 500 / 400) < 0.01


def test_generate_ambient_occlusion_returns_grayscale_image_same_size() -> None:
    height = Image.new('L', (64, 64), color=255)

    ao = generate_ambient_occlusion(height, radius=8, strength=1.2)

    assert ao.mode == 'L'
    assert ao.size == height.size


def test_generate_ambient_occlusion_darkens_recessed_area() -> None:
    height = Image.new('L', (64, 64), color=220)
    for x in range(20, 44):
        for y in range(20, 44):
            height.putpixel((x, y), 40)

    ao = generate_ambient_occlusion(height, radius=6, strength=1.8)

    assert ao.getpixel((32, 32)) < ao.getpixel((8, 8))


def test_generate_ambient_occlusion_supports_inverted_height() -> None:
    height = Image.new('L', (64, 64), color=30)
    for x in range(20, 44):
        for y in range(20, 44):
            height.putpixel((x, y), 220)

    ao = generate_ambient_occlusion(height, radius=6, strength=1.8, invert_height=True)

    assert ao.getpixel((32, 32)) < ao.getpixel((8, 8))


def test_generate_ambient_occlusion_rejects_invalid_parameters() -> None:
    height = Image.new('L', (32, 32), color=128)

    try:
        generate_ambient_occlusion(height, radius=0)
    except ValueError as error:
        assert '半径' in str(error)
    else:
        raise AssertionError('generate_ambient_occlusion should reject invalid radius')


def test_split_rgb_channels_returns_three_grayscale_images() -> None:
    image = Image.new('RGB', (2, 1))
    image.putpixel((0, 0), (255, 10, 5))
    image.putpixel((1, 0), (7, 128, 240))

    channels = split_rgb_channels(image)

    assert set(channels.keys()) == {'R', 'G', 'B'}
    assert channels['R'].mode == 'L'
    assert channels['G'].mode == 'L'
    assert channels['B'].mode == 'L'
    assert channels['R'].getpixel((0, 0)) == 255
    assert channels['G'].getpixel((1, 0)) == 128
    assert channels['B'].getpixel((1, 0)) == 240
