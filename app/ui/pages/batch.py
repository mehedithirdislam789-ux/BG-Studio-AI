"""Sequential batch image processing."""

import os
from pathlib import Path

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
    QProgressBar,
    QFileDialog,
    QLabel,
)

from app.errors import AppError, CancelledError
from app.ui.widgets import (
    heading,
    muted,
    button,
    confirm,
    show_error,
    show_success,
    UploadArea,
)


class BatchPage(QWidget):

    def __init__(self, controller):
        super().__init__()

        self.c = controller
        self.paths = []
        self.statuses = []
        self.running = False
        self.labels = []

        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            20, 16, 20, 16
        )

        title = heading("")
        self.labels.append((title, "batch"))

        layout.addWidget(title)

        description = muted("")

        self.labels.append(
            (description, "batch_description")
        )

        layout.addWidget(description)

        self.upload = UploadArea("")

        self.labels.append(
            (self.upload.label, "add_images")
        )

        self.upload.clicked.connect(
            self.import_images
        )

        self.upload.files_dropped.connect(
            self.add_paths
        )

        layout.addWidget(self.upload)

        self.table = QTableWidget(0, 3)

        self.table.setAlternatingRowColors(True)

        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        layout.addWidget(self.table, 1)

        self.credits = QLabel()
        layout.addWidget(self.credits)

        self.progress = QProgressBar()
        self.progress.setRange(0, 100)

        layout.addWidget(self.progress)

        controls = QHBoxLayout()

        self.add_button = self.make_button(
            "add_images", self.import_images
        )

        self.clear_button = self.make_button(
            "clear", self.clear
        )

        self.process_button = self.make_button(
            "process_all", self.process, True
        )

        self.cancel_button = self.make_button(
            "cancel", self.cancel
        )

        self.folder_button = self.make_button(
            "open_folder", self.open_folder
        )

        for control in (
            self.add_button,
            self.clear_button,
            self.process_button,
            self.cancel_button,
            self.folder_button,
        ):
            controls.addWidget(control)

        layout.addLayout(controls)

        self.c.translator.changed.connect(
            self.retranslate
        )

        self.c.busy_changed.connect(
            self.busy_changed
        )

        self.retranslate()
        self.update_controls()

    def make_button(
        self, key, callback, primary=False
    ):

        control = button("", callback, primary)
        self.labels.append((control, key))

        return control

    def retranslate(self):

        for widget, key in self.labels:
            widget.setText(self.c.tr(key))

        self.table.setHorizontalHeaderLabels([
            self.c.tr("filename"),
            self.c.tr("status"),
            self.c.tr("details"),
        ])

        self.credits.setText(
            f"{self.c.tr('credits')}: "
            f"{len(self.paths)}"
        )

        for index, (status, detail) in enumerate(
            self.statuses
        ):

            self.table.setItem(
                index, 1,
                QTableWidgetItem(
                    self.c.tr(status)
                ),
            )

            self.table.setItem(
                index, 2,
                QTableWidgetItem(
                    self.c.tr(detail) if detail else ""
                ),
            )

    def import_images(self):

        paths, _ = QFileDialog.getOpenFileNames(
            self,
            self.c.tr("add_images"),
            "",
            "Images (*.jpg *.jpeg *.png *.webp)",
        )

        self.add_paths(paths)

    def add_paths(self, paths):

        if self.c.is_busy():
            return

        for path in paths:

            path = str(Path(path))

            if path in self.paths:
                continue

            if Path(path).suffix.lower() not in (
                ".jpg", ".jpeg", ".png", ".webp"
            ):
                continue

            row = len(self.paths)

            self.paths.append(path)
            self.statuses.append(("waiting", ""))

            self.table.insertRow(row)

            self.table.setItem(
                row, 0,
                QTableWidgetItem(Path(path).name),
            )

        self.retranslate()
        self.update_controls()

    def clear(self):

        if self.c.is_busy():
            return

        self.paths.clear()
        self.statuses.clear()

        self.table.setRowCount(0)
        self.progress.setValue(0)

        self.retranslate()
        self.update_controls()

    def update_controls(self):

        busy = self.c.is_busy()

        self.upload.setEnabled(not busy)
        self.add_button.setEnabled(not busy)
        self.clear_button.setEnabled(not busy)

        self.process_button.setEnabled(
            not busy and bool(self.paths)
        )

        self.cancel_button.setEnabled(
            busy and self.running
        )

    def process(self):

        if not self.paths:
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

        if not self.c.settings.get(
            "privacy_accepted"
        ):

            if not confirm(
                self,
                self.c.tr("privacy_title"),
                self.c.tr("privacy_message"),
            ):
                return

            self.c.settings.set(
                "privacy_accepted", True
            )

        indices = [
            i for i, (status, _) in enumerate(
                self.statuses
            )
            if status != "completed"
        ]

        if not indices:
            return

        if not confirm(
            self,
            self.c.tr("credits"),
            self.c.tr(
                "credits_warning",
                count=len(indices),
            ),
        ):
            return

        allow_resize = confirm(
            self,
            self.c.tr("resize_title"),
            self.c.tr("resize_question"),
        )

        paths = self.paths.copy()

        directory = self.c.settings.get(
            "export_directory"
        )

        fmt = self.c.settings.get(
            "export_format"
        )

        quality = self.c.settings.get(
            "export_quality"
        )

        self.running = True

        self.progress.setValue(0)

        def operation(worker):

            completed = 0

            for index in indices:

                if worker.cancelled():
                    raise CancelledError()

                path = paths[index]

                worker.item_updated.emit(
                    index, "processing", ""
                )

                try:

                    image = self.c.images.load(path)

                    result, record_id = (
                        self.c.process_image(
                            worker,
                            path,
                            image,
                            allow_resize,
                        )
                    )

                    extension = (
                        self.c.exports.EXTENSIONS[
                            fmt.upper()
                        ]
                    )

                    destination = (
                        self.c.exports.unique_path(
                            directory,
                            path,
                            extension,
                        )
                    )

                    output = self.c.exports.save(
                        result,
                        destination,
                        fmt,
                        quality,
                    )

                    self.c.history.update_output(
                        record_id,
                        output,
                    )

                    worker.item_updated.emit(
                        index,
                        "completed",
                        str(output),
                    )

                except CancelledError:

                    worker.item_updated.emit(
                        index,
                        "cancelled",
                        "",
                    )

                    raise

                except AppError as error:

                    worker.item_updated.emit(
                        index,
                        "failed",
                        error.code,
                    )

                    if error.code in (
                        "invalid_key",
                        "missing_key",
                        "quota_exhausted",
                        "rate_limit",
                        "connection_error",
                        "timeout",
                        "server_error",
                    ):
                        raise

                completed += 1

                worker.progress.emit(
                    completed,
                    len(indices),
                )

            return completed

        started = self.c.start(
            operation,
            self.finished,
            self.failed,
            self.update_progress,
            self.update_item,
        )

        if not started:
            self.running = False

    def update_item(self, row, status, detail):

        self.statuses[row] = (status, detail)

        self.retranslate()

    def update_progress(self, current, total):

        self.progress.setValue(
            int(current * 100 / max(total, 1))
        )

    def finished(self, result):

        show_success(
            self, self.c, "batch_done"
        )

    def failed(self, code):

        show_error(self, self.c, code)

    def busy_changed(self, busy):

        if not busy:
            self.running = False

        self.update_controls()

    def cancel(self):

        if confirm(
            self,
            self.c.tr("cancel"),
            self.c.tr("cancel_warning"),
        ):
            self.c.cancel()

    def open_folder(self):

        directory = self.c.settings.get(
            "export_directory"
        )

        try:

            Path(directory).mkdir(
                parents=True,
                exist_ok=True,
            )

            os.startfile(directory)

        except OSError:

            show_error(
                self, self.c, "file_missing"
            )