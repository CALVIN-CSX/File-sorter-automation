# File Sorter Automation

A lightweight Windows file-automation utility built in Python that monitors a target directory in real time and routes files into destination folders based on their extensions. Designed for continuous background use as either a standalone `.exe` or a Python script.

---

## Features

- **Real-Time Monitoring:** Uses `watchdog` to detect newly created and renamed/moved files immediately.
- **Startup Scan (`OnBoot`):** Organizes pre-existing top-level files when the application launches without waiting for download stability timers.
- **Download Stability Detection:** Polls live files every 2 seconds until their size stays unchanged for 20 seconds, preventing incomplete files from being moved mid-download.
- **Temporary File Filtering:** Automatically ignores active browser and download-manager artifacts (`.crdownload`, `.part`, `.tmp`, `.fdmdownload`).
- **Decoupled Background Queue:** Processes file events on a dedicated background worker thread so `watchdog` event listeners never block during disk I/O.
- **Same-Folder Guard:** Skips files whose mapped destination (or `default` fallback) points back to `watch_folder`.
- **Background Logging:** Writes all moves, skipped files, warnings, and errors to `logs.log`.
- **Standalone Windows Executable:** Runs without a Python installation and resolves paths dynamically whether executed as `.py` or frozen `.exe`.

---

## Quick Start (Standalone Executable)

The compiled executable requires no Python setup—only `FileSorter.exe` and `mapping.json` in the same folder:

```text
FileSorter/
├── FileSorter.exe
└── mapping.json
```

1. Create `mapping.json` using the configuration format below and place it beside `FileSorter.exe`.
2. Double-click `FileSorter.exe` to start monitoring in the background.
3. Check `logs.log` (created automatically in the same directory) to verify activity.

### Run Automatically at Windows Startup

1. Right-click `FileSorter.exe` and select **Create shortcut**.
2. Press `Win + R`, type `shell:startup`, and press **Enter**.
3. Move the shortcut into the Startup folder.

---

## Configuration (`mapping.json`)

```json
{
  "watch_folder": "C:\\Users\\YourName\\Downloads",
  "mappings": {
    ".jpg": "C:\\Users\\YourName\\Pictures",
    ".png": "C:\\Users\\YourName\\Pictures",
    ".pdf": "C:\\Users\\YourName\\Documents",
    ".docx": "C:\\Users\\YourName\\Documents",
    ".txt": "C:\\Users\\YourName\\Documents",
    ".mp3": "C:\\Users\\YourName\\Music",
    ".mp4": "C:\\Users\\YourName\\Videos",
    "default": "C:\\Users\\YourName\\Documents"
  }
}
```

- **`watch_folder`:** The directory monitored for incoming files (non-recursive).
- **`mappings`:** Maps lowercase file extensions to destination directories.
- **`default`:** Fallback directory for any extension not explicitly listed in `mappings`.
- Use absolute Windows paths with escaped backslashes (`\\`), and ensure all configured folders already exist on disk.

---

## Running from Source

1. Install the dependency:
   ```bash
   pip install watchdog
   ```
2. Copy `template_mapping.json` to `mapping.json` and update the paths for your machine.
3. Start the service:
   ```bash
   python main.py
   ```
4. Press `Ctrl+C` in the terminal to stop the observer and finish any queued moves cleanly.

---

## How It Works

```text
Startup (OnBoot) ──► Scan top-level files ──► Skip same-folder rules ──► Queue (no stability wait)
                                                                                 │
Live Event (created/moved) ──► Queue (with stability wait) ──────────────────────┤
                                                                                 ▼
                                                                       Ignore temp extensions
                                                                                 │
                                                                                 ▼
                                                                  Wait for 20s stable file size
                                                                                 │
                                                                                 ▼
                                                                  Resolve extension / default
                                                                                 │
                                                                                 ▼
                                                                    Move via shutil.move()
```

- **Non-recursive monitoring:** Subdirectories inside `watch_folder` are ignored, so destination folders can safely live inside `watch_folder` (for example, `Downloads\Torrents`) without triggering repeat events.

---

## Design Decisions

- **Producer–Consumer Queue:** File stability checks can take 20+ seconds per download. Offloading file processing to a `queue.Queue` and background worker thread keeps `watchdog` responsive to rapid bursts of filesystem events.
- **20-Second Stability Polling:** Browsers and download managers frequently create a file before writing data. Checking `os.path.getsize()` every 2 seconds until 10 consecutive checks match avoids moving partial files or hitting Windows file-lock `PermissionError` exceptions.
- **Frozen Path Resolution:** `main.py` checks `sys.frozen` at startup so `mapping.json` and `logs.log` are always resolved relative to `sys.executable` when packaged with PyInstaller, and relative to `__file__` when run from source.

---

## Project Structure

```text
File-sorter-automation/
├── main.py                  # Entry point: config loading, logging, observer lifecycle
├── file_handler.py          # Watchdog event handler, worker queue, stability & move logic
├── template_mapping.json    # Example configuration template
├── tests/
│   ├── test_on_boot.py      # Sandbox test for startup file scanning
│   └── Full_app_test.py     # End-to-end sandbox test with live watchdog events
├── .gitignore
└── README.md
```

---

## Running Tests

Both test scripts create an isolated `tests/sandbox/` directory automatically without touching your personal folders:

```bash
# Verify startup scan behavior (runs immediately)
python tests/test_on_boot.py

# Verify full lifecycle including live browser-style .crdownload renames (~25 seconds)
python tests/Full_app_test.py
```

---

## Logging

Runtime events are written to `logs.log` in the application directory:

- Service startup and `Ctrl+C` shutdown
- Files detected on boot and via live filesystem events
- Temporary files ignored and same-folder files skipped
- Stability wait notifications and successful file moves
- Missing configuration files, invalid destination mappings, and Windows `PermissionError` exceptions