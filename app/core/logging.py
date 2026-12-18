import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


LOG_DIRECTORY = Path(__file__).resolve().parents[2] / "logs"
MAX_LOG_BYTES = 5 * 1024 * 1024
BACKUP_COUNT = 5

_configured_handlers: list[logging.Handler] = []


def configure_logging(
    level: str | int = logging.INFO,
    *,
    log_directory: Path = LOG_DIRECTORY,
) -> None:
    if isinstance(level, str):
        resolved_level = getattr(logging, level.upper(), None)
        if not isinstance(resolved_level, int):
            raise ValueError(f"Invalid logging level: {level}")
        level = resolved_level

    root_logger = logging.getLogger()
    for handler in _configured_handlers:
        root_logger.removeHandler(handler)
        handler.close()
    _configured_handlers.clear()

    log_directory.mkdir(parents=True, exist_ok=True)
    formatter = logging.Formatter(
        "%(asctime)s %(levelname)s %(name)s - %(message)s"
    )
    for filename, handler_level in (
        ("app.log", logging.INFO),
        ("error.log", logging.ERROR),
    ):
        handler = RotatingFileHandler(
            log_directory / filename,
            maxBytes=MAX_LOG_BYTES,
            backupCount=BACKUP_COUNT,
            encoding="utf-8",
        )
        handler.setLevel(handler_level)
        handler.setFormatter(formatter)
        root_logger.addHandler(handler)
        _configured_handlers.append(handler)

    root_logger.setLevel(level)


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
