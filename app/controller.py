"""Central application controller."""

from pathlib import Path

from PySide6.QtCore import QObject, Signal

from app.config import Settings
from app.errors import AppError, CancelledError
from app.localization.translator import Translator
from app.services.credentials import CredentialService
from app.services.api_client import CutoutLabsClient
from app.services.image_service import ImageService
from app.services.export_service import ExportService
from app.services.history_service import HistoryService
from app.workers.processing_worker import ProcessingWorker


class ApplicationController(QObject):

    busy_changed = Signal(bool)
    history_changed = Signal()
    theme_changed = Signal(str)

    def __init__(self):
        super().__init__()

        self.settings = Settings()

        self.translator = Translator(
            self.settings.get("language")
        )

        self.credentials = CredentialService()
        self.api = CutoutLabsClient(self.credentials)
        self.images = ImageService()
        self.exports = ExportService()
        self.history = HistoryService()

        self.worker = None

    def tr(self, key, **values):
        return self.translator.tr(key, **values)

    def is_busy(self):
        return self.worker is not None

    def start(
        self,
        operation,
        success,
        failure,
        progress=None,
        item_updated=None,
    ):

        if self.is_busy():
            failure("busy")
            return False

        worker = ProcessingWorker(operation, self)

        self.worker = worker

        worker.succeeded.connect(success)
        worker.failed.connect(failure)
        worker.finished.connect(self._finished)

        if progress:
            worker.progress.connect(progress)

        if item_updated:
            worker.item_updated.connect(item_updated)

        self.busy_changed.emit(True)

        worker.start()

        return True

    def _finished(self):

        worker = self.worker
        self.worker = None

        if worker:
            worker.deleteLater()

        self.busy_changed.emit(False)
        self.history_changed.emit()

    def cancel(self):

        if self.worker:
            self.worker.cancel()

    def process_image(
        self,
        worker,
        path,
        image,
        allow_resize,
    ):

        content, mime = self.images.prepare_upload(
            image,
            allow_resize,
        )

        if worker.cancelled():
            raise CancelledError()

        result = self.api.remove_background(
            content,
            Path(path).stem + ".png",
            mime,
            worker.cancelled,
        )

        processed = self.images.decode_result(result)

        record_id = self.history.add(
            Path(path).name,
            width=processed.width,
            height=processed.height,
        )

        return processed, record_id

    def set_theme(self, theme):

        self.settings.set("theme", theme)
        self.theme_changed.emit(theme)

    def set_language(self, language):

        self.settings.set("language", language)
        self.translator.set_language(language)