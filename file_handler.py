import os
import shutil
import time
import logging
from watchdog.events import FileSystemEventHandler

logger = logging.getLogger("logs")


class FileHandler(FileSystemEventHandler):
    def __init__(self, mapping):
        self.mapping = mapping# Store mapping passed from main.py

    def is_file_stable(self, file_path, check_interval=2, stable_time=20):
        #function to wait for file to download
        stable_count = 0
        required_stable_checks = stable_time // check_interval
        previous_size = -1

        while True:
            try:
                current_size = os.path.getsize(file_path)
            except FileNotFoundError:
                # File disappeared (maybe deleted or moved by something else)
                logger.error(f"Failed to move {file_path}: File not found.")
                return False

            if current_size != previous_size:
                stable_count = 0  # Size changed, reset the counter
                previous_size = current_size
            else:
                stable_count += 1
                if stable_count >= required_stable_checks:
                    return True  # Size hasn't changed for the required duration

            time.sleep(check_interval)

    def process_file(self, file_path):
        filename = os.path.basename(file_path)
        extension = os.path.splitext(filename)[1].lower()

        # Ignore temp/incomplete downloads immediately
        if filename.endswith(('.crdownload', '.part', '.tmp', '.fdmdownload')):
            logger.info(f"Ignoring temporary file: {filename}")
            return

        destination_folder = self.mapping.get(extension, self.mapping.get("default"))
        if not destination_folder:
            logger.error("No valid destination folder found, including default.")
            return

        destination_path = os.path.join(destination_folder, filename)
        logger.info(f"Event triggered for: {file_path}")

        # Wait for the file size to become stable before attempting to move
        logger.info(f"Waiting for {filename} to finish downloading/writing...")
        if not self.is_file_stable(file_path):
            logger.warning(f"File {file_path} was behaving strangely. Skipping.")
            return

        # Attempt the move after check
        try:
            shutil.move(file_path, destination_path)
            logger.info(f"Successfully moved {file_path} to {destination_path}")
        except PermissionError:
            logger.error(f"PermissionError: {file_path} is having permission error. Skipping.")
        except Exception as e:
            logger.error(f"Failed to move {file_path}: {e}")

    def on_created(self, event):
        if not event.is_directory:
            self.process_file(event.src_path)

    def on_moved(self, event):
        if not event.is_directory:
            self.process_file(event.dest_path)