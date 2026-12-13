"""Image export service."""

import os
import tempfile
from pathlib import Path

from PIL import Image

from app.errors import StorageError


class ExportService:

    FORMATS = {
        "PNG": "PNG",
        "JPG": "JPEG",
        "WEBP": "WEBP",
    }

    EXTENSIONS = {
        "PNG": ".png",
        "JPG": ".jpg",
        "WEBP": ".webp",
    }

    @classmethod
    def save(
        cls,
        image,
        destination,
        image_format="PNG",
        quality=95,
        background_colour="#FFFFFF",
    ):

        image_format = image_format.upper()

        if image_format not in cls.FORMATS:
            raise StorageError("unsupported_image")

        destination = Path(destination)

        destination = destination.with_suffix(
            cls.EXTENSIONS[image_format]
        )

        temporary = None

        try:

            destination.parent.mkdir(
                parents=True,
                exist_ok=True,
            )

            result = image.convert("RGBA")

            options = {}

            if image_format == "JPG":

                background = Image.new(
                    "RGBA",
                    result.size,
                    background_colour,
                )

                result = Image.alpha_composite(
                    background,
                    result,
                ).convert("RGB")

                options["quality"] = quality

            elif image_format == "WEBP":

                options["quality"] = quality
                options["method"] = 4

            with tempfile.NamedTemporaryFile(
                dir=destination.parent,
                suffix=destination.suffix,
                delete=False,
            ) as file:

                temporary = Path(file.name)

            result.save(
                temporary,
                format=cls.FORMATS[image_format],
                **options,
            )

            os.replace(
                temporary,
                destination,
            )

            return destination

        except OSError as error:

            if getattr(error, "errno", None) == 28:
                raise StorageError(
                    "disk_full"
                ) from None

            raise StorageError("save_failed") from None

        finally:

            if temporary and temporary.exists():

                try:
                    temporary.unlink()
                except OSError:
                    pass

    @staticmethod
    def unique_path(directory, filename, extension):

        directory = Path(directory)
        stem = Path(filename).stem

        candidate = directory / (
            f"{stem}_removed{extension}"
        )

        counter = 1

        while candidate.exists():

            candidate = directory / (
                f"{stem}_removed_{counter}{extension}"
            )

            counter += 1

        return candidate