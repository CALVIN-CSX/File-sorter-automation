import logging
import os
import shutil
import sys
import time
from pathlib import Path
from watchdog.observers import Observer

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from file_handler import FileHandler

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")


def test_full_application():
    sandbox = Path(__file__).resolve().parent / "sandbox"
    if sandbox.exists():
        shutil.rmtree(sandbox)

    watch_dir = sandbox / "watch"
    wallpapers_dir = sandbox / "Wallpapers"
    setups_dir = sandbox / "setups"

    for folder in (watch_dir, wallpapers_dir, setups_dir):
        folder.mkdir(parents=True)

    # 1. Create files that exist BEFORE the app starts (tests OnBoot)
    (watch_dir / "boot_wallpaper.png").write_text("existing image")
    (watch_dir / "existing_archive.rar").write_text("should stay in watch_folder")

    test_config = {
        "watch_folder": str(watch_dir),
        "mappings": {
            ".png": str(wallpapers_dir),
            ".jpg": str(wallpapers_dir),
            ".exe": str(setups_dir),
            ".rar": str(watch_dir),
            "default": str(watch_dir),
        },
    }

    # 2. Start the service just like main.py does
    handler = FileHandler(test_config)
    handler.OnBoot()

    observer = Observer()
    observer.schedule(handler, str(watch_dir), recursive=False)
    observer.start()

    try:
        # 3. Simulate a new .exe dropped into the folder while running (triggers on_created)
        time.sleep(1)
        (watch_dir / "installer.exe").write_text("new setup file")

        # 4. Simulate a browser download: write to .crdownload, then rename (triggers on_moved)
        temp_download = watch_dir / "downloaded_pic.jpg.crdownload"
        final_download = watch_dir / "downloaded_pic.jpg"
        temp_download.write_text("downloading chunk 1...")
        time.sleep(2)
        temp_download.write_text("downloading chunk 2... complete")
        os.rename(temp_download, final_download)

        # Wait for the queue + 20s stability timer on live files to finish
        print("\nWaiting ~25 seconds for live stability checks and moves to complete...")
        time.sleep(25)
        handler.queue.join()

    finally:
        # 5. Test clean shutdown
        observer.stop()
        observer.join()

    print("\n--- Final Sandbox State ---")
    for folder in (watch_dir, wallpapers_dir, setups_dir):
        files = [f.name for f in folder.iterdir() if f.is_file()]
        print(f"{folder.name}/ -> {files}")


if __name__ == "__main__":
    test_full_application()