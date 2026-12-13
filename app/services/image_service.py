"""Local image validation and editing."""

import io
import math
import warnings
from pathlib import Path

from PIL import (
    Image,
    ImageOps,
    ImageColor,
    UnidentifiedImageError,
)

from app.config import (
    MAX_IMAGE_BYTES,
    MAX_IMAGE_PIXELS,
    SUPPORTED_FORMATS,
)

from app.errors import ImageError


class ImageService:

    LOCAL_PIXEL_LIMIT = 50_000_000

    @classmethod
    def load(cls, path):

        path = Path(path)

        if not path.is_file():
            raise ImageError("file_missing")

        try:

            with warnings.catch_warnings():

                warnings.simplefilter(
                    "error",
                    Image.DecompressionBombWarning,
                )

                with Image.open(path) as image:

                    if image.format not in SUPPORTED_FORMATS:
                        raise ImageError("unsupported_image")

                    if getattr(image, "n_frames", 1) > 1:
                        raise ImageError("unsupported_image")

                    if (
                        image.width * image.height
                        > cls.LOCAL_PIXEL_LIMIT
                    ):
                        raise ImageError("image_too_large")

                    image.load()

                    corrected = ImageOps.exif_transpose(
                        image
                    )

                    return corrected.convert("RGBA")

        except ImageError:
            raise

        except (
            OSError,
            ValueError,
            UnidentifiedImageError,
            Image.DecompressionBombError,
            Image.DecompressionBombWarning,
        ):
            raise ImageError("corrupted_image") from None

    @staticmethod
    def requires_resize(image, path):

        return (
            image.width * image.height
            > MAX_IMAGE_PIXELS
            or Path(path).stat().st_size
            > MAX_IMAGE_BYTES
        )

    @staticmethod
    def prepare_upload(image, allow_resize=False):

        prepared = image.copy()

        pixels = prepared.width * prepared.height

        if pixels > MAX_IMAGE_PIXELS:

            if not allow_resize:
                raise ImageError("resize_required")

            scale = math.sqrt(
                MAX_IMAGE_PIXELS / pixels
            )

            prepared = prepared.resize(
                (
                    max(1, int(prepared.width * scale)),
                    max(1, int(prepared.height * scale)),
                ),
                Image.Resampling.LANCZOS,
            )

        while True:

            buffer = io.BytesIO()

            prepared.save(
                buffer,
                format="PNG",
            )

            content = buffer.getvalue()

            if len(content) <= MAX_IMAGE_BYTES:
                return content, "image/png"

            if not allow_resize:
                raise ImageError("resize_required")

            if min(prepared.size) <= 32:
                raise ImageError("image_too_large")

            prepared = prepared.resize(
                (
                    max(1, int(prepared.width * 0.85)),
                    max(1, int(prepared.height * 0.85)),
                ),
                Image.Resampling.LANCZOS,
            )

    @staticmethod
    def decode_result(content):

        try:

            with Image.open(
                io.BytesIO(content)
            ) as image:

                if image.width * image.height > 50_000_000:
                    raise ImageError("unexpected_response")

                if (
                    "A" not in image.getbands()
                    and "transparency" not in image.info
                ):
                    raise ImageError("unexpected_response")

                image.load()

                return image.convert("RGBA")

        except ImageError:
            raise

        except Exception:
            raise ImageError(
                "unexpected_response"
            ) from None

    @staticmethod
    def composite(
        foreground,
        mode="transparent",
        colour="#FFFFFF",
        background=None,
    ):

        foreground = foreground.convert("RGBA")

        if mode == "transparent":
            return foreground.copy()

        if mode == "image":

            if background is None:
                raise ImageError("file_missing")

            base = ImageOps.fit(
                background.convert("RGBA"),
                foreground.size,
                method=Image.Resampling.LANCZOS,
            )

        else:

            base = Image.new(
                "RGBA",
                foreground.size,
                ImageColor.getcolor(
                    colour,
                    "RGBA",
                ),
            )

        return Image.alpha_composite(
            base,
            foreground,
        )

    @staticmethod
    def preview(image, size=(1000, 1000)):

        result = image.copy()

        result.thumbnail(
            size,
            Image.Resampling.LANCZOS,
        )

        return result