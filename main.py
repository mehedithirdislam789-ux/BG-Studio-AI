"""BG Studio AI application entry point."""

import sys

from PySide6.QtWidgets import (
    QApplication,
    QMessageBox,
)
from PySide6.QtGui import QIcon

from app import (
    APP_NAME,
    APP_VERSION,
    APP_PUBLISHER,
)

from app.config import (
    initialize_storage,
    resource_path,
)

from app.logger import configure_logging
from app.controller import ApplicationController
from app.ui.main_window import MainWindow


def main():

    application = QApplication(sys.argv)

    application.setApplicationName(APP_NAME)
    application.setApplicationVersion(APP_VERSION)

    application.setOrganizationName(
        APP_PUBLISHER
    )

    application.setStyle("Fusion")

    application.setWindowIcon(
        QIcon(
            str(resource_path("assets/logo.svg"))
        )
    )

    try:

        initialize_storage()

        logger = configure_logging()

        logger.info(
            "BG Studio AI started."
        )

        controller = ApplicationController()

        window = MainWindow(controller)

        window.show()

        return application.exec()

    except Exception as error:

        QMessageBox.critical(
            None,
            APP_NAME,
            "Application initialization failed.\n\n"
            "Ensure the D drive is available and "
            "the application dependencies are installed.\n\n"
            f"Error type: {type(error).__name__}",
        )

        return 1


if __name__ == "__main__":
    sys.exit(main())