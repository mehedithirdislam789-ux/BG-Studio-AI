import logging
from logging.handlers import RotatingFileHandler

from app.config import LOG_DIR


def configure_logging():

    logger = logging.getLogger("BGStudioAI")

    logger.setLevel(logging.INFO)
    logger.propagate = False

    if logger.handlers:
        return logger

    LOG_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    handler = RotatingFileHandler(
        LOG_DIR / "application.log",
        maxBytes=1_000_000,
        backupCount=3,
        encoding="utf-8",
    )

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )

    handler.setFormatter(formatter)

    logger.addHandler(handler)

    return logger


def get_logger():
    return configure_logging()