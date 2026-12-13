"""Application translation manager."""

import json

from PySide6.QtCore import QObject, Signal

from app.config import resource_path


class Translator(QObject):

    changed = Signal()

    def __init__(self, language="en"):
        super().__init__()

        self.language = "en"
        self.translations = {}

        self.set_language(language)

    def set_language(self, language):

        if language not in ("en", "de"):
            language = "en"

        path = resource_path(
            f"app/localization/{language}.json"
        )

        with path.open("r", encoding="utf-8") as file:
            self.translations = json.load(file)

        self.language = language
        self.changed.emit()

    def tr(self, key, **values):

        text = self.translations.get(key, key)

        if values:
            return text.format(**values)

        return text