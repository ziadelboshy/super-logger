import os
import time
import logging
import argparse
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


class ChangeHandler(FileSystemEventHandler):
    def __init__(self, logger, log_directory):
        self.logger = logger
        self.log_directory = self._normalise_path(log_directory)

    @staticmethod
    def _normalise_path(path):
        return os.path.normcase(os.path.abspath(path))

    def _is_log_path(self, path):
        """Return whether *path* is the log directory or one of its children."""
        try:
            return os.path.commonpath(
                [self.log_directory, self._normalise_path(path)]
            ) == self.log_directory
        except ValueError:
            # Paths on different drives cannot be compared on Windows.
            return False

    def on_any_event(self, event):
        # Don't log changes in the output directory itself, including moved files.
        if self._is_log_path(event.src_path) or self._is_log_path(
            getattr(event, "dest_path", event.src_path)
        ):
            return

        log_message = f"{event.event_type.capitalize()} - Path: {event.src_path}"
        if event.is_directory:
            log_message = f"Directory {log_message}"

        self.logger.info(log_message)

        if event.event_type == 'moved':
            log_message = f"Moved from {event.src_path} to {event.dest_path}"
            self.logger.info(log_message)


def setup_logging(log_directory):
    if not os.path.exists(log_directory):
        os.makedirs(log_directory)

    # Use the current date for the log file name
    log_filename = datetime.now().strftime("%Y-%m-%d.log")
    log_filepath = os.path.join(log_directory, log_filename)

    # Create a logger
    logger = logging.getLogger('SuperLogger')
    logger.setLevel(logging.INFO)

    # Create a file handler
    handler = logging.FileHandler(log_filepath)
    handler.setLevel(logging.INFO)

    # Create a logging format with 12-hour time
    formatter = logging.Formatter('%(asctime)s - %(message)s', datefmt='%I:%M:%S %p')
    handler.setFormatter(formatter)

    # Add the handler to the logger
    # Avoid adding handlers if they already exist, to prevent duplicate logs
    if not logger.handlers:
        logger.addHandler(handler)

    return logger


def main():
    parser = argparse.ArgumentParser(description="A tool to monitor and log real-time changes in a specified folder.")
    parser.add_argument("path", nargs='?', default=None, help="The full path of the folder to monitor.")
    args = parser.parse_args()

    watch_path = args.path

    try:
        if not watch_path:
            watch_path = input("Enter the full path of the folder to monitor: ")

        watch_path = os.path.abspath(watch_path)
        if not os.path.isdir(watch_path):
            print(f"Error: The path '{watch_path}' is not a valid directory.")
            return

        print(f"Monitoring folder: {watch_path}")
        print("Press Ctrl+C to stop logging.")

        # Set up the logging directory path
        log_dir = os.path.join(watch_path, 'logs')

        # Get the logger instance
        logger = setup_logging(log_dir)

        # Set up the watchdog observer
        event_handler = ChangeHandler(logger, log_dir)
        observer = Observer()
        observer.schedule(event_handler, watch_path, recursive=True)
        observer.start()

        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            observer.stop()
            print("\nLogger stopped.")
        observer.join()
    except Exception as e:
        print(f"An unexpected error occurred: {e}")


if __name__ == "__main__":
    main()
