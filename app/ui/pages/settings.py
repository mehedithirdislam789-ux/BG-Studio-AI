"""Application settings page."""

from pathlib import Path

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QFormLayout,
    QLineEdit,
    QComboBox,
    QSpinBox,
    QLabel,
    QFileDialog,
    QScrollArea,
)

from app.errors import AppError
from app.ui.widgets import (
    heading,
    muted,
    card,
    button,
    confirm,
    show_error,
    show_success,
)


class SettingsPage(QWidget):

    def __init__(self, controller):
        super().__init__()

        self.c = controller
        self.labels = []

        self.verified = False

        outer = QVBoxLayout(self)

        outer.setContentsMargins(
            20, 16, 20, 16
        )

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)

        content = QWidget()
        layout = QVBoxLayout(content)

        title = heading("")
        self.labels.append((title, "settings"))

        layout.addWidget(title)

        api_card = card()
        api_layout = QVBoxLayout(api_card)

        api_title = QLabel("")
        self.labels.append(
            (api_title, "api_configuration")
        )

        api_layout.addWidget(api_title)
        api_layout.addWidget(QLabel("Cutout Labs"))

        self.key = QLineEdit()

        self.key.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        api_layout.addWidget(self.key)

        controls = QHBoxLayout()

        self.save_key_button = self.make_button(
            "save_key", self.save_key, True
        )

        self.delete_key_button = self.make_button(
            "delete_key", self.delete_key
        )

        self.verify_button = self.make_button(
            "verify", self.verify
        )

        for control in (
            self.save_key_button,
            self.delete_key_button,
            self.verify_button,
        ):
            controls.addWidget(control)

        api_layout.addLayout(controls)

        self.connection_status = muted("")
        api_layout.addWidget(self.connection_status)

        self.quota = muted("")
        api_layout.addWidget(self.quota)

        api_layout.addWidget(
            muted("Windows Credential Manager")
        )

        layout.addWidget(api_card)

        appearance = card()
        appearance_layout = QVBoxLayout(appearance)

        appearance_title = QLabel("")

        self.labels.append(
            (appearance_title, "appearance")
        )

        appearance_layout.addWidget(
            appearance_title
        )

        form = QFormLayout()

        self.language = QComboBox()

        self.language.addItem("English", "en")
        self.language.addItem("Deutsch", "de")

        self.language.setCurrentIndex(
            max(
                0,
                self.language.findData(
                    self.c.settings.get("language")
                ),
            )
        )

        self.theme = QComboBox()

        self.theme.addItem("", "dark")
        self.theme.addItem("", "light")

        self.theme.setCurrentIndex(
            max(
                0,
                self.theme.findData(
                    self.c.settings.get("theme")
                ),
            )
        )

        language_label = QLabel("")
        theme_label = QLabel("")

        self.labels.extend([
            (language_label, "language"),
            (theme_label, "theme"),
        ])

        form.addRow(language_label, self.language)
        form.addRow(theme_label, self.theme)

        appearance_layout.addLayout(form)

        layout.addWidget(appearance)

        export_card = card()
        export_layout = QVBoxLayout(export_card)

        export_title = QLabel("")

        self.labels.append(
            (export_title, "export_preferences")
        )

        export_layout.addWidget(export_title)

        export_form = QFormLayout()

        self.directory = QLineEdit(
            self.c.settings.get("export_directory")
        )

        directory_row = QHBoxLayout()
        directory_row.addWidget(self.directory)

        directory_row.addWidget(
            self.make_button("browse", self.browse)
        )

        self.format = QComboBox()
        self.format.addItems(["PNG", "JPG", "WebP"])

        self.format.setCurrentText(
            self.c.settings.get("export_format")
        )

        self.quality = QSpinBox()
        self.quality.setRange(10, 100)

        self.quality.setValue(
            self.c.settings.get("export_quality")
        )

        for key, field in (
            ("location", directory_row),
            ("format", self.format),
            ("quality", self.quality),
        ):

            label = QLabel("")
            self.labels.append((label, key))

            export_form.addRow(label, field)

        export_layout.addLayout(export_form)

        export_layout.addWidget(
            self.make_button(
                "save",
                self.save_preferences,
                True,
            )
        )

        layout.addWidget(export_card)
        layout.addStretch()

        scroll.setWidget(content)
        outer.addWidget(scroll)

        self.language.currentIndexChanged.connect(
            self.change_language
        )

        self.theme.currentIndexChanged.connect(
            self.change_theme
        )

        self.c.translator.changed.connect(
            self.retranslate
        )

        self.c.busy_changed.connect(
            self.busy_changed
        )

        self.retranslate()

    def make_button(
        self, key, callback, primary=False
    ):

        control = button("", callback, primary)
        self.labels.append((control, key))

        return control

    def retranslate(self):

        for widget, key in self.labels:
            widget.setText(self.c.tr(key))

        self.key.setPlaceholderText(
            self.c.tr("key_placeholder")
        )

        self.theme.setItemText(
            0, self.c.tr("dark")
        )

        self.theme.setItemText(
            1, self.c.tr("light")
        )

        self.connection_status.setText(
            self.c.tr(
                "connected" if self.verified
                else "not_connected"
            )
        )

        remaining = self.c.api.remaining

        self.quota.setText(
            f"{self.c.tr('credits')}: "
            f"{remaining if remaining is not None else self.c.tr('unknown')}"
        )

    def save_key(self):

        try:

            self.c.credentials.save_key(
                self.key.text()
            )

            self.key.clear()
            self.verified = False
            self.c.api.remaining = None

            self.retranslate()

            show_success(
                self, self.c, "key_saved"
            )

        except AppError as error:

            show_error(self, self.c, error.code)

    def delete_key(self):

        if not confirm(
            self,
            self.c.tr("delete_key"),
            self.c.tr("delete_key_question"),
        ):
            return

        try:

            self.c.credentials.delete_key()

            self.verified = False
            self.c.api.remaining = None

            self.key.clear()
            self.retranslate()

            show_success(
                self, self.c, "key_deleted"
            )

        except AppError as error:

            show_error(self, self.c, error.code)

    def verify(self):

        self.c.start(
            lambda worker:
            self.c.api.verify_account(),
            self.verified_account,
            self.verification_failed,
        )

    def verified_account(self, account):

        self.verified = True

        # Only use an explicit remaining-quota field.
        # Do not infer credits from unrelated numbers.
        remaining = account.get("remaining")

        if isinstance(remaining, int):

            self.c.api.remaining = remaining

        self.retranslate()

        show_success(
            self, self.c, "connected"
        )

    def verification_failed(self, code):

        self.verified = False
        self.retranslate()

        show_error(self, self.c, code)

    def change_language(self, *_):

        self.c.set_language(
            self.language.currentData()
        )

    def change_theme(self, *_):

        self.c.set_theme(
            self.theme.currentData()
        )

    def browse(self):

        path = QFileDialog.getExistingDirectory(
            self,
            self.c.tr("select_folder"),
            self.directory.text(),
        )

        if path:
            self.directory.setText(path)

    def save_preferences(self):

        directory = self.directory.text().strip()

        if not directory:

            show_error(
                self, self.c, "save_failed"
            )

            return

        try:

            Path(directory).mkdir(
                parents=True,
                exist_ok=True,
            )

            self.c.settings.set(
                "export_directory", directory
            )

            self.c.settings.set(
                "export_format",
                self.format.currentText(),
            )

            self.c.settings.set(
                "export_quality",
                self.quality.value(),
            )

            show_success(
                self, self.c, "settings_saved"
            )

        except OSError:

            show_error(
                self, self.c, "save_failed"
            )

    def busy_changed(self, busy):

        self.save_key_button.setEnabled(not busy)
        self.delete_key_button.setEnabled(not busy)
        self.verify_button.setEnabled(not busy)