"""Background task execution."""

import threading

from PySide6.QtCore import QThread, Signal

from app.errors import AppError, CancelledError
from app.logger import get_logger


class ProcessingWorker(QThread):

    succeeded = Signal(object)
    failed = Signal(str)
    progress = Signal(int, int)
    item_updated = Signal(int, str, str)

    def __init__(self, operation, parent=None):
        super().__init__(parent)

        self.operation = operation
        self.cancel_event = threading.Event()

    def cancel(self):
        self.cancel_event.set()

    def cancelled(self):
        return self.cancel_event.is_set()

    def run(self):

        try:
            if self.cancelled():
                raise CancelledError()

            result = self.operation(self)

            if self.cancelled():
                raise CancelledError()

            self.succeeded.emit(result)

        except AppError as error:
            self.failed.emit(error.code)

        except Exception as error:
            get_logger().error(
                "Worker failure: %s",
                type(error).__name__,
            )

            self.failed.emit("unexpected_error")