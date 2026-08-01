import os
import time
import unittest
from unittest.mock import patch, MagicMock
from super_logger.main import setup_logging, ChangeHandler
import logging
from datetime import datetime
from watchdog.events import FileModifiedEvent, DirCreatedEvent, FileMovedEvent

class TestSuperLogger(unittest.TestCase):
    def setUp(self):
        self.test_dir = 'test_temp'
        os.makedirs(self.test_dir, exist_ok=True)
        self.logs_dir = os.path.join(self.test_dir, 'logs')

    def tearDown(self):
        # Shutdown the logger to release file handlers
        logging.shutdown()
        # Clean up the test directory
        for root, dirs, files in os.walk(self.test_dir, topdown=False):
            for name in files:
                try:
                    os.remove(os.path.join(root, name))
                except OSError:
                    pass  # Ignore errors during cleanup
            for name in dirs:
                try:
                    os.rmdir(os.path.join(root, name))
                except OSError:
                    pass
        try:
            os.rmdir(self.test_dir)
        except OSError:
            pass

    def test_setup_logging(self):
        logger = setup_logging(self.logs_dir)
        self.assertIsInstance(logger, logging.Logger)
        self.assertEqual(logger.name, 'SuperLogger')
        self.assertTrue(os.path.exists(self.logs_dir))
        log_filename = datetime.now().strftime("%Y-%m-%d.log")
        self.assertTrue(os.path.exists(os.path.join(self.logs_dir, log_filename)))

    def test_change_handler_file_event(self):
        mock_logger = MagicMock()
        handler = ChangeHandler(mock_logger, self.logs_dir)
        event = FileModifiedEvent(src_path='/path/to/file.txt')
        handler.on_any_event(event)
        mock_logger.info.assert_called_with('Modified - Path: /path/to/file.txt')

    def test_change_handler_dir_event(self):
        mock_logger = MagicMock()
        handler = ChangeHandler(mock_logger, self.logs_dir)
        event = DirCreatedEvent(src_path='/path/to/dir')
        handler.on_any_event(event)
        mock_logger.info.assert_called_with('Directory Created - Path: /path/to/dir')

    def test_change_handler_move_event(self):
        mock_logger = MagicMock()
        handler = ChangeHandler(mock_logger, self.logs_dir)
        event = FileMovedEvent(src_path='/path/to/src', dest_path='/path/to/dest')
        handler.on_any_event(event)
        calls = [
            unittest.mock.call('Moved - Path: /path/to/src'),
            unittest.mock.call('Moved from /path/to/src to /path/to/dest')
        ]
        mock_logger.info.assert_has_calls(calls)

    def test_change_handler_ignore_logs(self):
        mock_logger = MagicMock()
        handler = ChangeHandler(mock_logger, self.logs_dir)
        event = FileModifiedEvent(src_path=os.path.join(self.logs_dir, 'some.log'))
        handler.on_any_event(event)
        mock_logger.info.assert_not_called()

    def test_change_handler_does_not_ignore_unrelated_paths(self):
        mock_logger = MagicMock()
        handler = ChangeHandler(mock_logger, self.logs_dir)
        event = FileModifiedEvent(
            src_path=os.path.join(self.test_dir, 'catalogs', 'some.log')
        )
        handler.on_any_event(event)
        mock_logger.info.assert_called_with(
            f'Modified - Path: {os.path.join(self.test_dir, "catalogs", "some.log")}'
        )

if __name__ == '__main__':
    unittest.main()
