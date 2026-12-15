import os
import sys
import time
import json
import logging
from file_handler import FileHandler
from watchdog.observers import Observer

#DYNAMIC PATH RESOLUTION
if getattr(sys, 'frozen', False):
    # If running as a PyInstaller compiled .exe
    base_dir = os.path.dirname(sys.executable)
else:
    # If running as a normal .py script
    base_dir = os.path.dirname(os.path.abspath(__file__))

log_path = os.path.join(base_dir, "logs.log")
config_path = os.path.join(base_dir, "mapping.json")

l = logging.getLogger("logs")
handler1 = logging.FileHandler(log_path)
formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
handler1.setFormatter(formatter)
l.addHandler(handler1)
l.setLevel(logging.INFO)


try:
    with open(config_path, "r", encoding="utf-8") as f:
        config = json.load(f)
    source_folder = config["watch_folder"]
except Exception as e:
    l.critical(f"Failed to load config from {config_path}: {e}")
    sys.exit(1)

if __name__ == "__main__":
    l.info("Starting File Automation Service...")
    handler = FileHandler(config)
    handler.OnBoot()

    observer = Observer()
    observer.schedule(handler, source_folder, recursive=False)
    observer.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        l.info("Observer Stopped via KeyboardInterrupt")
    except Exception as e:
        l.error(f"Unexpected error: {e}")
        observer.stop()

    observer.join()
    handler.queue.join()  # Wait for any queued file moves to finish before exiting