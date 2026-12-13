"""Secure API credential management."""

from keyring.backends.Windows import WinVaultKeyring
from keyring.errors import PasswordDeleteError

from app.errors import AppError


class CredentialService:

    SERVICE_NAME = "SkillToStartup.BGStudioAI"
    ACCOUNT_NAME = "CutoutLabs"

    def __init__(self):
        self.backend = WinVaultKeyring()

    def save_key(self, api_key):

        api_key = api_key.strip()

        if not api_key:
            raise AppError("missing_key")

        try:
            self.backend.set_password(
                self.SERVICE_NAME,
                self.ACCOUNT_NAME,
                api_key,
            )

        except Exception:
            raise AppError("credential_error") from None

    def get_key(self):

        try:
            return self.backend.get_password(
                self.SERVICE_NAME,
                self.ACCOUNT_NAME,
            ) or ""

        except Exception:
            raise AppError("credential_error") from None

    def has_key(self):
        return bool(self.get_key())

    def delete_key(self):

        try:
            self.backend.delete_password(
                self.SERVICE_NAME,
                self.ACCOUNT_NAME,
            )

        except PasswordDeleteError:
            pass

        except Exception:
            raise AppError("credential_error") from None