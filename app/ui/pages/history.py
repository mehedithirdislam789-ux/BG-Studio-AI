"""Processing history page."""

import os
from pathlib import Path
from datetime import datetime

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QAbstractItemView,
)

from app.ui.widgets import (
    heading,
    muted,
    button,
    confirm,
    show_error,
)


class HistoryPage(QWidget):

    def __init__(self, controller):
        super().__init__()

        self.c = controller
        self.records = []

        layout = QVBoxLayout(self)

        layout.setContentsMargins(
            20, 16, 20, 16
        )

        self.title = heading("")
        self.description = muted("")

        layout.addWidget(self.title)
        layout.addWidget(self.description)

        self.table = QTableWidget(0, 5)

        self.table.setAlternatingRowColors(True)

        self.table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectionBehavior.SelectRows
        )

        self.table.setSelectionMode(
            QAbstractItemView.SelectionMode.SingleSelection
        )

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.table.cellDoubleClicked.connect(
            lambda *_: self.open_image()
        )

        layout.addWidget(self.table, 1)

        controls = QHBoxLayout()

        self.refresh_button = button(
            "", self.refresh
        )

        self.open_button = button(
            "", self.open_image
        )

        self.folder_button = button(
            "", self.open_folder
        )

        self.clear_button = button(
            "", self.clear_history
        )

        for control in (
            self.refresh_button,
            self.open_button,
            self.folder_button,
            self.clear_button,
        ):
            controls.addWidget(control)

        layout.addLayout(controls)

        self.c.history_changed.connect(
            self.refresh
        )

        self.c.translator.changed.connect(
            self.retranslate
        )

        self.c.busy_changed.connect(
            lambda busy:
            self.clear_button.setEnabled(not busy)
        )

        self.retranslate()

    def retranslate(self):

        self.title.setText(
            self.c.tr("history")
        )

        self.description.setText(
            self.c.tr("history_description")
        )

        self.refresh_button.setText(
            self.c.tr("refresh")
        )

        self.open_button.setText(
            self.c.tr("open_image")
        )

        self.folder_button.setText(
            self.c.tr("open_folder")
        )

        self.clear_button.setText(
            self.c.tr("clear_history")
        )

        self.table.setHorizontalHeaderLabels([
            self.c.tr("filename"),
            self.c.tr("date"),
            self.c.tr("dimensions"),
            self.c.tr("status"),
            self.c.tr("location"),
        ])

        self.refresh()

    def refresh(self):

        try:
            self.records = self.c.history.get_all()

        except Exception:

            show_error(
                self, self.c, "history_error"
            )

            return

        self.table.setRowCount(
            len(self.records)
        )

        for row, record in enumerate(self.records):

            try:

                date = datetime.fromisoformat(
                    record["processed_at"]
                ).astimezone().strftime(
                    "%Y-%m-%d %H:%M"
                )

            except ValueError:

                date = record["processed_at"]

            values = [
                record["original_name"],
                date,
                (
                    f'{record["width"]} × '
                    f'{record["height"]}'
                ),
                self.c.tr(record["status"]),
                record["output_path"] or "—",
            ]

            for column, value in enumerate(values):

                item = QTableWidgetItem(str(value))

                item.setToolTip(str(value))

                self.table.setItem(
                    row, column, item
                )

    def selected_path(self):

        row = self.table.currentRow()

        if row < 0:

            show_error(
                self, self.c, "no_selection"
            )

            return None

        path = self.records[row]["output_path"]

        if not path or not Path(path).is_file():

            show_error(
                self, self.c, "file_missing"
            )

            return None

        return Path(path)

    def open_image(self):

        path = self.selected_path()

        if path:

            try:
                os.startfile(str(path))

            except OSError:

                show_error(
                    self, self.c, "file_missing"
                )

    def open_folder(self):

        path = self.selected_path()

        if path:

            try:
                os.startfile(str(path.parent))

            except OSError:

                show_error(
                    self, self.c, "file_missing"
                )

    def clear_history(self):

        if self.c.is_busy():
            return

        if confirm(
            self,
            self.c.tr("clear_history"),
            self.c.tr("clear_history_question"),
        ):

            try:

                self.c.history.clear()
                self.refresh()

            except Exception:

                show_error(
                    self, self.c, "history_error"
                )