"""Generate Windows application icon."""

import os
import sys
import io
from pathlib import Path

os.environ.setdefault(
    "QT_QPA_PLATFORM",
    "offscreen",
)

from PySide6.QtCore import (
    Qt,
    QBuffer,
    QIODevice,
)
from PySide6.QtGui import (
    QGuiApplication,
    QImage,
    QPainter,
)
from PySide6.QtSvg import QSvgRenderer

from PIL import Image


ROOT = Path(__file__).resolve().parent.parent

SVG_FILE = ROOT / "assets" / "logo.svg"
ICON_FILE = ROOT / "assets" / "app.ico"


def main():

    application = QGuiApplication(sys.argv)

    renderer = QSvgRenderer(str(SVG_FILE))

    if not renderer.isValid():
        raise RuntimeError("Invalid SVG logo.")

    image = QImage(
        256,
        256,
        QImage.Format.Format_ARGB32,
    )

    image.fill(
        Qt.GlobalColor.transparent
    )

    painter = QPainter(image)

    renderer.render(painter)

    painter.end()

    buffer = QBuffer()

    buffer.open(
        QIODevice.OpenModeFlag.WriteOnly
    )

    image.save(buffer, "PNG")

    content = bytes(buffer.data())

    with Image.open(
        io.BytesIO(content)
    ) as icon:

        icon.save(
            ICON_FILE,
            format="ICO",
            sizes=[
                (16, 16),
                (24, 24),
                (32, 32),
                (48, 48),
                (64, 64),
                (128, 128),
                (256, 256),
            ],
        )

    print("Application icon generated:")
    print(ICON_FILE)


if __name__ == "__main__":
    main()