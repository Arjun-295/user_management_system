import logging
import os
import tempfile
import unittest
from logging.handlers import RotatingFileHandler
from pathlib import Path
from unittest.mock import patch

from app.core.config import Settings
from app.core.logging import BACKUP_COUNT, MAX_LOG_BYTES, configure_logging, get_logger


class LoggingConfigurationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.root_logger = logging.getLogger()
        cls.original_handlers = cls.root_logger.handlers.copy()
        cls.original_level = cls.root_logger.level
        cls.temp_directory = tempfile.TemporaryDirectory()
        cls.log_directory = Path(cls.temp_directory.name)

    @classmethod
    def tearDownClass(cls) -> None:
        for handler in cls.root_logger.handlers.copy():
            if (
                isinstance(handler, RotatingFileHandler)
                and Path(handler.baseFilename).parent == cls.log_directory
            ):
                cls.root_logger.removeHandler(handler)
                handler.close()

        cls.root_logger.setLevel(cls.original_level)
        for handler in cls.original_handlers:
            if handler not in cls.root_logger.handlers:
                cls.root_logger.addHandler(handler)
        cls.temp_directory.cleanup()

    def setUp(self) -> None:
        configure_logging("INFO", log_directory=self.log_directory)
        for handler in logging.getLogger().handlers:
            if (
                isinstance(handler, RotatingFileHandler)
                and Path(handler.baseFilename).parent == self.log_directory
            ):
                handler.flush()
                handler.stream.seek(0)
                handler.stream.truncate()

        for path in self.log_directory.iterdir():
            if path.name not in {"app.log", "error.log"}:
                path.unlink()

    def test_creates_files_with_required_rotation_settings(self) -> None:
        app_log = self.log_directory / "app.log"
        error_log = self.log_directory / "error.log"
        self.assertTrue(app_log.is_file())
        self.assertTrue(error_log.is_file())

        handlers = {
            Path(handler.baseFilename).name: handler
            for handler in logging.getLogger().handlers
            if isinstance(handler, RotatingFileHandler)
            and Path(handler.baseFilename).parent == self.log_directory
        }
        self.assertEqual(set(handlers), {"app.log", "error.log"})
        for handler in handlers.values():
            self.assertEqual(handler.maxBytes, MAX_LOG_BYTES)
            self.assertEqual(handler.backupCount, BACKUP_COUNT)
        self.assertEqual(handlers["app.log"].level, logging.INFO)
        self.assertEqual(handlers["error.log"].level, logging.ERROR)

    def test_configured_level_filters_lower_severity_records(self) -> None:
        configure_logging("WARNING", log_directory=self.log_directory)
        logger = get_logger("tests.logging.level")
        logger.info("should not appear")
        logger.warning("warning should appear")

        app_contents = (self.log_directory / "app.log").read_text(
            encoding="utf-8"
        )
        self.assertNotIn("should not appear", app_contents)
        self.assertIn("warning should appear", app_contents)

    def test_error_log_contains_only_error_and_critical_records(self) -> None:
        logger = get_logger("tests.logging.separation")
        logger.info("info record")
        logger.warning("warning record")
        logger.error("error record")
        logger.critical("critical record")

        app_contents = (self.log_directory / "app.log").read_text(
            encoding="utf-8"
        )
        error_contents = (self.log_directory / "error.log").read_text(
            encoding="utf-8"
        )
        self.assertIn("info record", app_contents)
        self.assertIn("warning record", app_contents)
        self.assertIn("error record", app_contents)
        self.assertIn("critical record", app_contents)
        self.assertNotIn("info record", error_contents)
        self.assertNotIn("warning record", error_contents)
        self.assertIn("error record", error_contents)
        self.assertIn("critical record", error_contents)

    def test_rotating_handler_creates_backup_files(self) -> None:
        app_handler = next(
            handler
            for handler in logging.getLogger().handlers
            if isinstance(handler, RotatingFileHandler)
            and Path(handler.baseFilename).name == "app.log"
            and Path(handler.baseFilename).parent == self.log_directory
        )
        app_handler.maxBytes = 160
        logger = get_logger("tests.logging.rotation")

        for index in range(10):
            logger.info("rotation record %d: %s", index, "x" * 100)

        app_handler.flush()
        self.assertTrue((self.log_directory / "app.log.1").is_file())
        self.assertLessEqual(
            len(list(self.log_directory.glob("app.log.*"))),
            BACKUP_COUNT,
        )

    def test_log_level_can_be_set_from_environment(self) -> None:
        with patch.dict(
            os.environ,
            {
                "DATABASE_URL": "sqlite://",
                "SECRET_KEY": "test-secret",
                "LOG_LEVEL": "WARNING",
            },
        ):
            settings = Settings()

        self.assertEqual(settings.LOG_LEVEL, "WARNING")


if __name__ == "__main__":
    unittest.main()
