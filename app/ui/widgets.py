"""Reusable application widgets."""

from pathlib import Path

from PySide6.QtCore import (
    Qt,
    Signal,
    QRect,
    QPropertyAnimation,
)
from PySide6.QtGui import (
    QColor,
    QPainter,
    QImage,
    QPixmap,
)
from PySide6.QtWidgets import (
    QWidget,
    QFrame,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QDialog,
    QLineEdit,
    QComboBox,
    QSpinBox,
    QFileDialog,
    QMessageBox,
    QFormLayout,
)

from PIL.ImageQt import ImageQt

from app.services.image_service import ImageService
from app.services.export_service import ExportService


def button(text, callback=None, primary=False):

    widget = QPushButton(text)

    widget.setCursor(
        Qt.CursorShape.PointingHandCursor
    )

    if primary:
        widget.setObjectName("primary")

    if callback:
        widget.clicked.connect(callback)

    return widget


def heading(text):

    label = QLabel(text)
    label.setObjectName("heading")

    return label


def muted(text):

    label = QLabel(text)
    label.setObjectName("muted")
    label.setWordWrap(True)

    return label


def card():

    frame = QFrame()
    frame.setObjectName("card")

    return frame


def confirm(parent, title, message):

    return QMessageBox.question(
        parent,
        title,
        message,
        QMessageBox.StandardButton.Yes
        | QMessageBox.StandardButton.No,
        QMessageBox.StandardButton.No,
    ) == QMessageBox.StandardButton.Yes


def show_error(parent, controller, code):

    QMessageBox.warning(
        parent,
        controller.tr("error"),
        controller.tr(code),
    )


def show_success(parent, controller, key):

    QMessageBox.information(
        parent,
        controller.tr("success"),
        controller.tr(key),
    )


def image_pixmap(image):

    if image is None:
        return QPixmap()

    preview = ImageService.preview(image)

    return QPixmap.fromImage(
        QImage(ImageQt(preview))
    )


class UploadArea(QFrame):

    clicked = Signal()
    files_dropped = Signal(list)

    def __init__(self, text, parent=None):
        super().__init__(parent)

        self.setObjectName("card")
        self.setAcceptDrops(True)

        self.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        layout = QVBoxLayout(self)

        self.label = QLabel(text)

        self.label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        self.label.setWordWrap(True)

        layout.addWidget(self.label)

        formats = muted("JPG · JPEG · PNG · WebP")

        formats.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )

        layout.addWidget(formats)

        self.setMinimumHeight(85)

    def mousePressEvent(self, event):

        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()

    def dragEnterEvent(self, event):

        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):

        paths = [
            url.toLocalFile()
            for url in event.mimeData().urls()
            if url.isLocalFile()
        ]

        if paths:
            self.files_dropped.emit(paths)
            event.acceptProposedAction()


class ImagePreview(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.pixmap = QPixmap()
        self.original = QPixmap()

        self.compare = False
        self.position = 50

        self.setMinimumSize(180, 200)

    def set_image(self, image):

        self.pixmap = image_pixmap(image)
        self.update()

    def set_comparison(self, original, processed):

        self.original = image_pixmap(original)
        self.pixmap = image_pixmap(processed)

        self.compare = True
        self.update()

    def set_position(self, value):

        self.position = value
        self.update()

    def draw_checkerboard(self, painter):

        size = 16

        for y in range(0, self.height(), size):
            for x in range(0, self.width(), size):

                colour = (
                    "#42495A"
                    if (x // size + y // size) % 2
                    else "#303747"
                )

                painter.fillRect(
                    x, y, size, size,
                    QColor(colour),
                )

    def draw_pixmap(self, painter, pixmap):

        if pixmap.isNull():
            return

        scaled = pixmap.scaled(
            self.size(),
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

        x = (self.width() - scaled.width()) // 2
        y = (self.height() - scaled.height()) // 2

        painter.drawPixmap(x, y, scaled)

    def paintEvent(self, event):

        painter = QPainter(self)

        self.draw_checkerboard(painter)
        self.draw_pixmap(painter, self.pixmap)

        if self.compare and not self.original.isNull():

            split = int(
                self.width() * self.position / 100
            )

            painter.save()

            painter.setClipRect(
                QRect(0, 0, split, self.height())
            )

            self.draw_checkerboard(painter)
            self.draw_pixmap(painter, self.original)

            painter.restore()

            painter.setPen(QColor("#FFFFFF"))

            painter.drawLine(
                split, 0, split, self.height()
            )

            painter.setBrush(QColor("#A78BFA"))

            painter.drawEllipse(
                split - 9,
                self.height() // 2 - 9,
                18,
                18,
            )

        painter.end()

    def mousePressEvent(self, event):

        if self.compare:
            self.update_position(event.position().x())

    def mouseMoveEvent(self, event):

        if self.compare and event.buttons() & Qt.MouseButton.LeftButton:
            self.update_position(event.position().x())

    def update_position(self, x):

        self.position = max(
            0,
            min(100, int(x * 100 / max(1, self.width()))),
        )

        self.update()


class TitleBar(QFrame):

    def __init__(self, window):
        super().__init__(window)

        self.window = window

        self.setObjectName("titlebar")
        self.setFixedHeight(48)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 0, 8, 0)

        layout.addWidget(QLabel("✧  BG Studio AI"))
        layout.addStretch()

        self.minimize = button(
            "—", window.showMinimized
        )

        self.maximize = button(
            "□", self.toggle_maximize
        )

        self.close_button = button(
            "×", window.close
        )

        for control in (
            self.minimize,
            self.maximize,
            self.close_button,
        ):
            control.setFixedWidth(40)
            layout.addWidget(control)

    def toggle_maximize(self):

        if self.window.isMaximized():
            self.window.showNormal()
        else:
            self.window.showMaximized()

    def mousePressEvent(self, event):

        if event.button() == Qt.MouseButton.LeftButton:

            handle = self.window.windowHandle()

            if handle:
                handle.startSystemMove()

    def mouseDoubleClickEvent(self, event):

        if event.button() == Qt.MouseButton.LeftButton:
            self.toggle_maximize()


class ExportDialog(QDialog):

    def __init__(
        self,
        controller,
        original_name,
        parent=None,
    ):

        super().__init__(parent)

        self.controller = controller
        tr = controller.tr

        self.setWindowTitle(tr("export"))
        self.resize(520, 280)

        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.filename = QLineEdit(
            Path(original_name).stem + "_removed"
        )

        self.format = QComboBox()
        self.format.addItems(["PNG", "JPG", "WebP"])

        self.format.setCurrentText(
            controller.settings.get("export_format")
        )

        self.quality = QSpinBox()
        self.quality.setRange(10, 100)

        self.quality.setValue(
            controller.settings.get("export_quality")
        )

        self.directory = QLineEdit(
            controller.settings.get("export_directory")
        )

        directory_row = QHBoxLayout()

        directory_row.addWidget(self.directory)

        directory_row.addWidget(
            button(tr("browse"), self.browse)
        )

        form.addRow(tr("filename"), self.filename)
        form.addRow(tr("format"), self.format)
        form.addRow(tr("quality"), self.quality)
        form.addRow(tr("location"), directory_row)

        layout.addLayout(form)

        self.warning = muted(tr("jpg_warning"))
        layout.addWidget(self.warning)

        actions = QHBoxLayout()

        actions.addStretch()

        actions.addWidget(
            button(tr("cancel"), self.reject)
        )

        actions.addWidget(
            button(tr("export"), self.validate, True)
        )

        layout.addLayout(actions)

        self.format.currentTextChanged.connect(
            self.update_format
        )

        self.update_format()

        self.destination = None

    def update_format(self, *_):

        selected = self.format.currentText()

        self.quality.setEnabled(selected != "PNG")
        self.warning.setVisible(selected == "JPG")

    def browse(self):

        directory = QFileDialog.getExistingDirectory(
            self,
            self.controller.tr("select_folder"),
            self.directory.text(),
        )

        if directory:
            self.directory.setText(directory)

    def validate(self):

        name = self.filename.text().strip()
        directory = self.directory.text().strip()

        invalid = '<>:"/\\|?*'

        if (
            not name
            or not directory
            or any(char in name for char in invalid)
            or name.endswith((" ", "."))
        ):
            show_error(
                self,
                self.controller,
                "save_failed",
            )

            return

        fmt = self.format.currentText().upper()

        extension = ExportService.EXTENSIONS[fmt]

        destination = (
            Path(directory) / name
        ).with_suffix(extension)

        if destination.exists():

            if not confirm(
                self,
                self.controller.tr("export"),
                self.controller.tr("overwrite"),
            ):
                return

        self.destination = destination
        self.accept()