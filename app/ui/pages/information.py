"""Application help and information pages."""

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QPixmap, QDesktopServices
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QScrollArea,
)

from app.config import resource_path
from app.ui.widgets import (
    heading,
    muted,
    card,
    button,
)


class InformationPage(QWidget):

    def __init__(self, controller, page):
        super().__init__()

        self.c = controller
        self.page = page

        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            20, 16, 20, 16
        )

        self.title = heading("")
        layout.addWidget(self.title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        panel = card()
        content = QVBoxLayout(panel)

        content.setContentsMargins(
            24, 24, 24, 24
        )

        if page == "about":

            logo = QLabel()

            pixmap = QPixmap(
                str(resource_path("assets/logo.svg"))
            )

            logo.setPixmap(
                pixmap.scaled(
                    100,
                    100,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )

            logo.setAlignment(
                Qt.AlignmentFlag.AlignCenter
            )

            content.addWidget(logo)

        self.text = muted("")

        self.text.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )

        content.addWidget(self.text)

        self.documentation = button(
            "",
            lambda: QDesktopServices.openUrl(
                QUrl("https://www.cutoutlabs.com/docs")
            ),
        )

        content.addWidget(self.documentation)

        content.addStretch()

        scroll.setWidget(panel)

        layout.addWidget(scroll, 1)

        self.c.translator.changed.connect(
            self.retranslate
        )

        self.retranslate()

    def retranslate(self):

        self.title.setText(
            self.c.tr(self.page)
        )

        self.text.setText(
            self.c.tr(f"{self.page}_text")
        )

        self.documentation.setText(
            self.c.tr("privacy_policy")
        )