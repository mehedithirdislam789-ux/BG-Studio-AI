"""Application-specific exceptions."""


class AppError(Exception):

    def __init__(self, code, message=""):
        self.code = code
        super().__init__(message or code)


class APIError(AppError):

    def __init__(
        self,
        code,
        message="",
        status=None,
        retry_after=None,
    ):
        super().__init__(code, message)

        self.status = status
        self.retry_after = retry_after


class ImageError(AppError):
    pass


class StorageError(AppError):
    pass


class CancelledError(AppError):

    def __init__(self):
        super().__init__("cancelled")