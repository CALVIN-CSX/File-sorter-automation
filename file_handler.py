import os,shutil,logging,time
from watchdog.events import FileSystemEventHandler
import queue,threading
from pathlib import Path

logger = logging.getLogger("logs")


class FileHandler(FileSystemEventHandler):
    def __init__(self, mapping):
        self.mapping = mapping# Store mapping passed from main.py
        self.queue = queue.Queue()
        self.thread = threading.Thread(target=self._worker_loop,daemon=True)
        self.thread.start()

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
    def split_file(self, file_path):
        file_name = os.path.basename(file_path)
        extension = os.path.splitext(file_name)[1].lower()
        return file_name, extension

    def checks_for_processing(self, file_path):
        filename,_=self.split_file(file_path)
        if filename.endswith(('.crdownload', '.part', '.tmp', '.fdmdownload')):
            logger.info(f"Ignoring temporary file: {filename}")
            return False
        return True

    def process_file(self, file_path, check_stability=True, check_processing=True):
        filename, extension = self.split_file(file_path)
        logger.info(f"Event triggered for: {file_path}")

        if check_processing and not self.checks_for_processing(file_path):
            return

        mappings = self.mapping.get("mappings", {})
        destination_folder = mappings.get(extension, mappings.get("default"))
        if not destination_folder:
            logger.error("No valid destination folder found, including default.")
            return

        if Path(file_path).parent.resolve() == Path(destination_folder).resolve():
            logger.info(f"Skipping {filename}: destination is the same as watch_folder.")
            return

        if check_stability:
            logger.info(f"Waiting for {filename} to finish downloading/writing...")
            if not self.is_file_stable(file_path):
                logger.warning(f"File {file_path} was behaving strangely. Skipping.")
                return

        destination_path = os.path.join(destination_folder, filename)
        try:
            shutil.move(file_path, destination_path)
            logger.info(f"Successfully moved {file_path} to {destination_path}")
        except PermissionError:
            logger.error(f"PermissionError: {file_path} is having permission error. Skipping.")
        except Exception as e:
            logger.error(f"Failed to move {file_path}: {e}")

    def matching_destination(self):
        watch_folder = self.mapping.get("watch_folder")
        mappings = self.mapping.get("mappings")
        if not watch_folder or not mappings:
            return {}

        watch_path = Path(watch_folder).resolve()
        matches = {}

        for ext, dest in mappings.items():
            if isinstance(dest, str) and dest.strip() and Path(dest).resolve() == watch_path:
                matches[ext] = dest

        return matches

    def OnBoot(self):
        watch_folder = self.mapping.get("watch_folder")
        if not watch_folder:
            logger.error("No watch_folder found in mapping.")
            return

        mappings = self.mapping.get("mappings", {})
        matches = self.matching_destination()

        with os.scandir(watch_folder) as entries:
            for entry in entries:
                if entry.is_file():
                    _, extension = self.split_file(entry.path)
                    if extension in matches or (extension not in mappings and "default" in matches):
                        continue
                    self.queue.put((entry.path, False))

    def on_created(self, event):
        if not event.is_directory:
            self.queue.put((event.src_path, True))

    def on_moved(self, event):
        if not event.is_directory:
            self.queue.put((event.dest_path, True))
    def _worker_loop(self):
        while True:
            file_path,check_stability = self.queue.get()
            try:
                self.process_file(file_path,check_stability=check_stability)
            finally:
                self.queue.task_done()