import logging
import shutil
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from file_handler import FileHandler

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")


def run_manual_check():
    sandbox = Path(__file__).resolve().parent / "sandbox"
    if sandbox.exists():
        shutil.rmtree(sandbox)  # Reset cleanly on each run

    watch_dir = sandbox / "watch"
    docs_dir = sandbox / "docs"
    images_dir = sandbox / "images"
    sub_dir = watch_dir / "subfolder"

    for folder in (watch_dir, docs_dir, images_dir, sub_dir):
        folder.mkdir(parents=True)

    # Create dummy files covering moves, temp files, same-folder rules, and subfolders
    (watch_dir / "notes.txt").write_text("hello")
    (watch_dir / "photo.jpg").write_text("fake image")
    (watch_dir / "archive.rar").write_text("stays in watch_folder via extension rule")
    (watch_dir / "unmapped.pdf").write_text("stays in watch_folder via default rule")
    (watch_dir / "downloading.crdownload").write_text("partial file")
    (sub_dir / "nested.txt").write_text("ignored subfolder file")

    test_config = {
        "watch_folder": str(watch_dir),
        "mappings": {
            ".txt": str(docs_dir),
            ".jpg": str(images_dir),
            ".rar": str(watch_dir),
            "default": str(watch_dir),
        },
    }

    print("\n--- Initial Folder Contents ---")
    for folder in (watch_dir, docs_dir, images_dir):
        files = [f.name for f in folder.iterdir() if f.is_file()]
        print(f"{folder.name}/ -> {files}")

    print("\n--- Starting OnBoot() ---")
    handler = FileHandler(test_config)
    handler.OnBoot()
    handler.queue.join()

    print("\n--- Final Folder Contents ---")
    for folder in (watch_dir, docs_dir, images_dir):
        files = [f.name for f in folder.iterdir() if f.is_file()]
        print(f"{folder.name}/ -> {files}")


if __name__ == "__main__":
    run_manual_check()