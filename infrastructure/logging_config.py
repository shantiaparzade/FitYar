
from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler

from infrastructure.json_storage.paths import LOGS_ROOT


def configure_logging() -> None:
    LOGS_ROOT.mkdir(parents=True, exist_ok=True)
    log_path = LOGS_ROOT / "fityar.log"

    root_logger = logging.getLogger("fityar")
    root_logger.setLevel(logging.INFO)

    file_handler = RotatingFileHandler(log_path, maxBytes=2 * 1024 * 1024, backupCount=3, encoding="utf-8")
    file_handler.setFormatter(logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s"))

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(logging.Formatter("[%(levelname)s] %(name)s: %(message)s"))

    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)
