"""Main image processing workspace."""

import os
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFileDialog,
    QColorDialog,
    QComboBox,
    QSlider,
    QProgressBar,
    QDialog,
)

from app.errors import AppError
from app.ui.widgets import (
    button,
    heading,
    muted,
    card,
    confirm,
    show_error,
    show_success,
    UploadArea,
    ImagePreview,
    ExportDialog,
)


class WorkspacePage(QWidget):

    def __init__(self, controller):
        super().__init__()

        self.c = controller

        self.path = None
        self.original = None
        self.foreground = None
        self.result = None
        self.record_id = None
        self.output_path = None

        self.states = []
        self.state_index = -1

        self.labels = []

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)

        self.title = heading("")
        self.labels.append((self.title, "workspace"))

        layout.addWidget(self.title)

        description = muted("")
        self.labels.append(
            (description, "workspace_description")
        )

        layout.addWidget(description)

        self.upload = UploadArea("")

        self.upload.clicked.connect(self.import_image)
        self.upload.files_dropped.connect(
            self.drop_images
        )

        self.labels.append(
            (self.upload.label, "drop")
        )

        layout.addWidget(self.upload)

        toolbar = QHBoxLayout()

        self.import_button = self.make_button(
            "import", self.import_image
        )

        toolbar.addWidget(self.import_button)
        toolbar.addStretch()

        self.comparison = QComboBox()

        self.comparison.addItems(["", ""])

        self.comparison.currentIndexChanged.connect(
            self.update_previews
        )

        toolbar.addWidget(self.comparison)

        self.reset_button = self.make_button(
            "reset", self.reset
        )

        toolbar.addWidget(self.reset_button)

        layout.addLayout(toolbar)

        self.side_container = QWidget()
        side = QHBoxLayout(self.side_container)

        side.setContentsMargins(0, 0, 0, 0)

        self.original_preview = ImagePreview()
        self.result_preview = ImagePreview()

        for key, preview in (
            ("original", self.original_preview),
            ("processed", self.result_preview),
        ):

            frame = card()
            panel = QVBoxLayout(frame)

            label = QLabel("")
            self.labels.append((label, key))

            panel.addWidget(label)
            panel.addWidget(preview, 1)

            side.addWidget(frame, 1)

        layout.addWidget(self.side_container, 1)

        self.slider_preview = ImagePreview()

        layout.addWidget(self.slider_preview, 1)

        self.slider = QSlider(
            Qt.Orientation.Horizontal
        )

        self.slider.setRange(0, 100)
        self.slider.setValue(50)

        self.slider.valueChanged.connect(
            self.slider_preview.set_position
        )

        layout.addWidget(self.slider)

        self.info = muted("")
        layout.addWidget(self.info)

        background_panel = card()

        background_layout = QVBoxLayout(
            background_panel
        )

        background_title = QLabel("")

        self.labels.append(
            (background_title, "background")
        )

        background_layout.addWidget(background_title)

        backgrounds = QHBoxLayout()

        self.edit_buttons = []

        actions = [
            (
                "transparent",
                lambda: self.apply_background(
                    "transparent"
                ),
            ),
            (
                "white",
                lambda: self.apply_background(
                    "solid", "#FFFFFF"
                ),
            ),
            (
                "black",
                lambda: self.apply_background(
                    "solid", "#000000"
                ),
            ),
            ("custom", self.custom_colour),
            ("replacement", self.replace_background),
            ("undo", self.undo),
            ("redo", self.redo),
        ]

        for key, callback in actions:

            control = self.make_button(key, callback)

            backgrounds.addWidget(control)
            self.edit_buttons.append(control)

        background_layout.addLayout(backgrounds)

        layout.addWidget(background_panel)

        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.hide()

        layout.addWidget(self.progress)

        footer = QHBoxLayout()

        self.remove_button = self.make_button(
            "remove",
            self.remove_background,
            True,
        )

        self.cancel_button = self.make_button(
            "cancel", self.cancel
        )

        self.export_button = self.make_button(
            "export", self.export
        )

        self.folder_button = self.make_button(
            "open_folder", self.open_folder
        )

        for control in (
            self.remove_button,
            self.cancel_button,
            self.export_button,
            self.folder_button,
        ):
            footer.addWidget(control)

        layout.addLayout(footer)

        self.running = False

        self.c.busy_changed.connect(
            self.busy_changed
        )

        self.c.translator.changed.connect(
            self.retranslate
        )

        self.retranslate()
        self.update_previews()

    def make_button(
        self,
        key,
        callback,
        primary=False,
    ):

        control = button("", callback, primary)

        self.labels.append((control, key))

        return control

    def retranslate(self):

        for widget, key in self.labels:
            widget.setText(self.c.tr(key))

        self.comparison.setItemText(
            0, self.c.tr("side")
        )

        self.comparison.setItemText(
            1, self.c.tr("slider")
        )

        self.update_info()

    def update_info(self):

        if self.original is None:
            self.info.setText(self.c.tr("no_image"))
            return

        image = self.result or self.original

        self.info.setText(
            f"{Path(self.path).name}  |  "
            f"{image.width} × {image.height} px"
        )

    def import_image(self):

        path, _ = QFileDialog.getOpenFileName(
            self,
            self.c.tr("select_image"),
            "",
            "Images (*.jpg *.jpeg *.png *.webp)",
        )

        if path:
            self.load_image(path)

    def drop_images(self, paths):

        if paths:
            self.load_image(paths[0])

    def load_image(self, path):

        if self.c.is_busy():
            return

        try:
            image = self.c.images.load(path)

        except AppError as error:
            show_error(self, self.c, error.code)
            return

        self.path = path
        self.original = image

        self.foreground = None
        self.result = None
        self.record_id = None
        self.output_path = None

        self.states.clear()
        self.state_index = -1

        self.update_previews()

    def reset(self):

        if self.c.is_busy():
            return

        self.path = None
        self.original = None
        self.foreground = None
        self.result = None
        self.record_id = None
        self.output_path = None

        self.states.clear()
        self.state_index = -1

        self.update_previews()

    def update_previews(self, *_):

        slider_mode = (
            self.comparison.currentIndex() == 1
        )

        self.side_container.setVisible(
            not slider_mode
        )

        self.slider_preview.setVisible(slider_mode)
        self.slider.setVisible(slider_mode)

        self.original_preview.set_image(self.original)
        self.result_preview.set_image(self.result)

        self.slider_preview.set_comparison(
            self.original,
            self.result,
        )

        self.update_info()
        self.update_controls()

    def update_controls(self):

        busy = self.c.is_busy()

        self.import_button.setEnabled(not busy)
        self.upload.setEnabled(not busy)
        self.reset_button.setEnabled(not busy)

        self.remove_button.setEnabled(
            not busy and self.original is not None
        )

        self.cancel_button.setEnabled(
            busy and self.running
        )

        self.export_button.setEnabled(
            not busy and self.result is not None
        )

        self.folder_button.setEnabled(
            self.output_path is not None
        )

        for control in self.edit_buttons:

            control.setEnabled(
                not busy and self.foreground is not None
            )

        self.edit_buttons[-2].setEnabled(
            not busy and self.state_index > 0
        )

        self.edit_buttons[-1].setEnabled(
            not busy
            and self.state_index < len(self.states) - 1
        )

    def authorize_upload(self):

        if not self.c.settings.get("privacy_accepted"):

            if not confirm(
                self,
                self.c.tr("privacy_title"),
                self.c.tr("privacy_message"),
            ):
                return False

            self.c.settings.set(
                "privacy_accepted", True
            )

        return True

    def remove_background(self):

        if self.original is None:
            return

        try:

            if not self.c.credentials.has_key():
                show_error(
                    self, self.c, "missing_key"
                )
                return

        except AppError as error:

            show_error(self, self.c, error.code)
            return

        if not self.authorize_upload():
            return

        allow_resize = confirm(
            self,
            self.c.tr("resize_title"),
            self.c.tr("resize_question"),
        )

        image = self.original.copy()
        path = self.path

        self.running = True

        self.progress.show()

        started = self.c.start(
            lambda worker: self.c.process_image(
                worker,
                path,
                image,
                allow_resize,
            ),
            self.processing_finished,
            self.processing_failed,
        )

        if not started:
            self.running = False
            self.progress.hide()

    def processing_finished(self, result):

        self.foreground, self.record_id = result

        self.result = self.foreground.copy()

        self.states = [
            ("transparent", "#FFFFFF", None)
        ]

        self.state_index = 0

        self.update_previews()

    def processing_failed(self, code):

        show_error(self, self.c, code)

    def busy_changed(self, busy):

        if not busy:

            self.running = False
            self.progress.hide()

        self.update_controls()

    def cancel(self):

        if confirm(
            self,
            self.c.tr("cancel"),
            self.c.tr("cancel_warning"),
        ):
            self.c.cancel()

    def apply_background(
        self,
        mode,
        colour="#FFFFFF",
        background=None,
    ):

        if self.foreground is None:
            return

        try:

            result = self.c.images.composite(
                self.foreground,
                mode,
                colour,
                background,
            )

        except AppError as error:

            show_error(self, self.c, error.code)
            return

        self.states = self.states[
            :self.state_index + 1
        ]

        self.states.append(
            (mode, colour, background)
        )

        self.states = self.states[-6:]

        self.state_index = len(self.states) - 1

        self.result = result

        self.update_previews()

    def custom_colour(self):

        colour = QColorDialog.getColor(
            parent=self
        )

        if colour.isValid():

            self.apply_background(
                "solid", colour.name()
            )

    def replace_background(self):

        path, _ = QFileDialog.getOpenFileName(
            self,
            self.c.tr("replacement"),
            "",
            "Images (*.jpg *.jpeg *.png *.webp)",
        )

        if not path:
            return

        try:

            image = self.c.images.load(path)

            image.thumbnail(
                self.foreground.size
            )

            self.apply_background(
                "image",
                background=image,
            )

        except AppError as error:

            show_error(self, self.c, error.code)

    def restore_state(self):

        mode, colour, background = (
            self.states[self.state_index]
        )

        self.result = self.c.images.composite(
            self.foreground,
            mode,
            colour,
            background,
        )

        self.update_previews()

    def undo(self):

        if self.state_index > 0:

            self.state_index -= 1
            self.restore_state()

    def redo(self):

        if self.state_index < len(self.states) - 1:

            self.state_index += 1
            self.restore_state()

    def export(self):

        if self.result is None:
            return

        dialog = ExportDialog(
            self.c,
            self.path,
            self,
        )

        if dialog.exec() != QDialog.DialogCode.Accepted:
            return

        image = self.result.copy()

        destination = dialog.destination
        fmt = dialog.format.currentText()
        quality = dialog.quality.value()

        def operation(worker):

            output = self.c.exports.save(
                image,
                destination,
                fmt,
                quality,
            )

            if self.record_id:

                self.c.history.update_output(
                    self.record_id,
                    output,
                )

            return output

        self.c.start(
            operation,
            self.export_finished,
            self.processing_failed,
        )

    def export_finished(self, output):

        self.output_path = output

        show_success(
            self, self.c, "exported"
        )

        self.update_controls()

    def open_folder(self):

        if self.output_path:

            try:
                os.startfile(
                    str(Path(self.output_path).parent)
                )

            except OSError:

                show_error(
                    self, self.c, "file_missing"
                )