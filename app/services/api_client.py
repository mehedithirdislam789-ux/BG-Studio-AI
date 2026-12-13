"""Cutout Labs REST API integration."""

import threading
import time

import requests

from app.config import (
    API_ACCOUNT_URL,
    API_REMOVE_URL,
    API_REQUEST_INTERVAL,
    API_TIMEOUT,
)

from app.errors import (
    APIError,
    CancelledError,
)

from app.logger import get_logger


class CutoutLabsClient:

    def __init__(self, credential_service):

        self.credentials = credential_service
        self.logger = get_logger()

        self._lock = threading.Lock()
        self._last_request = 0.0
        self._blocked_until = 0.0

        self.remaining = None

    def _headers(self):

        api_key = self.credentials.get_key()

        if not api_key:
            raise APIError("missing_key")

        return {
            "X-Api-Key": api_key,
            "User-Agent": "BGStudioAI/1.0.0",
        }

    def _wait(self, cancelled):

        while True:

            if cancelled():
                raise CancelledError()

            now = time.monotonic()

            delay = max(
                self._last_request
                + API_REQUEST_INTERVAL,
                self._blocked_until,
            ) - now

            if delay <= 0:
                return

            time.sleep(min(delay, 0.2))

    def _handle_response(self, response):

        remaining = (
            response.headers.get("X-Quota-Remaining")
            or response.headers.get("RateLimit-Remaining")
        )

        if remaining is not None:

            try:
                self.remaining = int(remaining)
            except ValueError:
                pass

        if response.status_code == 200:
            return

        retry_after = None

        try:
            retry_after = int(
                response.headers.get("Retry-After", "")
            )
        except ValueError:
            pass

        status = response.status_code

        if status == 429:

            self._blocked_until = (
                time.monotonic()
                + max(1, retry_after or 60)
            )

        codes = {
            400: "invalid_request",
            401: "invalid_key",
            402: "quota_exhausted",
            403: "invalid_key",
            413: "image_too_large",
            415: "unsupported_image",
            429: "rate_limit",
        }

        code = codes.get(
            status,
            "server_error" if status >= 500
            else "unexpected_response",
        )

        self.logger.warning(
            "API request failed: HTTP %s",
            status,
        )

        raise APIError(
            code,
            status=status,
            retry_after=retry_after,
        )

    def _request(
        self,
        method,
        url,
        cancelled=lambda: False,
        **kwargs,
    ):

        with self._lock:

            self._wait(cancelled)

            headers = self._headers()

            self._last_request = time.monotonic()

            try:

                response = requests.request(
                    method=method,
                    url=url,
                    headers=headers,
                    timeout=API_TIMEOUT,
                    allow_redirects=False,
                    **kwargs,
                )

            except requests.exceptions.Timeout:
                raise APIError("timeout") from None

            except requests.exceptions.SSLError:
                raise APIError("secure_connection_error") from None

            except requests.exceptions.ConnectionError:
                raise APIError("connection_error") from None

            except requests.exceptions.RequestException:
                raise APIError("network_error") from None

            self._handle_response(response)

            if cancelled():
                raise CancelledError()

            return response

    def verify_account(self):

        response = self._request(
            "GET",
            API_ACCOUNT_URL,
        )

        try:
            account = response.json()

        except ValueError:
            raise APIError(
                "unexpected_response"
            ) from None

        if not isinstance(account, dict):
            raise APIError("unexpected_response")

        return account

    def remove_background(
        self,
        image_bytes,
        filename,
        mime_type,
        cancelled=lambda: False,
    ):

        response = self._request(
            "POST",
            API_REMOVE_URL,
            cancelled=cancelled,
            files={
                "image_file": (
                    filename,
                    image_bytes,
                    mime_type,
                )
            },
            data={
                "size": "auto",
                "format": "png",
            },
        )

        content_type = response.headers.get(
            "Content-Type",
            "",
        ).lower()

        if not content_type.startswith("image/"):
            raise APIError("unexpected_response")

        if not response.content:
            raise APIError("unexpected_response")

        self.logger.info(
            "Background removal request completed."
        )

        return response.content