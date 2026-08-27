# 🗂️ Real-Time File Automation Tool

> A personal Windows file-automation utility built in Python and designed for daily use. The project monitors a folder in real time and automatically organizes files into configured directories based on their extensions.

The tool was developed iteratively through everyday use, with improvements driven by problems encountered during normal operation. This includes handling incomplete downloads, waiting for files to finish writing, logging background activity, and packaging the application as a standalone executable for Windows startup.

## 🚀 Features

- **Real-Time Folder Monitoring:** Uses `Watchdog` to detect newly created and moved files.
- **Automatic File Organization:** Routes files to destination folders based on their extensions.
- **Configurable Mappings:** Uses a `mapping.json` file to define the folder being monitored and destination paths.
- **Incomplete Download Handling:** Ignores temporary extensions such as `.crdownload`, `.part`, `.tmp`, and `.fdmdownload`.
- **File Stability Detection:** Waits for a file's size to remain unchanged before attempting to move it, preventing incomplete downloads from being processed.
- **Background Logging:** Records application events, warnings, and errors to `logs.log`.
- **Standalone Executable:** Can be packaged as a Windows `.exe` and configured to run automatically at startup.
- **Python Script Support:** Can also be run directly from the source code without using the executable.

## ⚙️ How It Works

The application follows a simple event-driven workflow:

```text
                    ┌─────────────────────┐
                    │     Watched Folder  │
                    └──────────┬──────────┘
                               │
                         File Event
                               │
                               ▼
                    ┌─────────────────────┐
                    │    FileHandler      │
                    │   Watchdog Event    │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ Temporary File?     │
                    └───────┬───────┬─────┘
                            │ Yes   │ No
                            ▼       ▼
                         Ignore   Check File
                                  Stability
                                     │
                                     ▼
                            ┌─────────────────┐
                            │ Stable Enough?  │
                            └──────┬─────┬────┘
                                   │ No  │ Yes
                                   │     ▼
                                   │  Resolve
                                   │  Destination
                                   │     │
                                   │     ▼
                                   │  Move File
                                   │
                                   ▼
                                Retry Check
```

### File Stability Detection

One of the main problems encountered during daily use was that a file could trigger a filesystem event before the download or file-writing operation had finished.

Instead of immediately moving the file, the application periodically checks its size. If the size continues changing, the stability counter is reset. Once the file size remains unchanged for the required period, the file is considered ready to process.

This prevents the application from moving incomplete downloads.

## 🧩 Configuration

The application uses a `mapping.json` file to define the directory to monitor and where files should be moved.

Example:

```json
{
  "watch_folder": "D:\\Downloads",
  "mappings": {
    ".torrent": "D:\\Rar\\Torrent",
    ".png": "D:\\Wallpapers",
    ".jpg": "D:\\Wallpapers",
    ".rar": "D:\\Rar",
    ".zip": "D:\\Rar",
    ".exe": "D:\\Setups",
    "default": "D:\\Rar"
  }
}
```

### Configuration Fields

- `watch_folder` — Directory that the application monitors.
- `mappings` — Maps file extensions to destination directories.
- `default` — Destination used when a file extension does not have a specific mapping.

## 🏗️ Project Structure

```text
File-sorter-automation/
│
├── file_sorter.py
│   └── Application entry point
│
├── file_handler.py
│   └── Filesystem event handling
│   └── File stability detection
│   └── File processing and movement
│
├── mapping_template.json
│   └── Example configuration
│
├── mapping.json
│   └── User-specific configuration
│
├── FileSorter.exe
│   └── Standalone Windows executable
│
└── logs.log
    └── Runtime application logs
```

## 🛠️ Technical Implementation

### Watchdog Event Handling

The application uses `watchdog` to monitor the configured directory and respond to filesystem events.

The `FileHandler` class processes:

- `on_created` events
- `on_moved` events

When a relevant event occurs, the application passes the file to the processing pipeline.

### Temporary File Filtering

Download managers and browsers may create temporary files while a download is still in progress. The application ignores:

```text
.crdownload
.part
.tmp
.fdmdownload
```

This prevents temporary download files from being incorrectly organized.

### File Stability Checking

Before moving a file, its size is checked repeatedly at a fixed interval.

```text
File detected
     │
     ▼
Check file size
     │
     ▼
Size changed? ─── Yes ──► Reset stability counter
     │
     No
     │
     ▼
Increment stability counter
     │
     ▼
Required stable period reached?
     │
     ├── No ──► Check again
     │
     └── Yes ──► Process file
```

### Logging

The application writes runtime information to `logs.log`, including:

- Files detected
- Temporary files ignored
- File stability checks
- Successful file moves
- Configuration failures
- Permission errors
- Unexpected runtime errors

Logging is particularly useful because the application is designed to operate in the background without requiring constant interaction through a terminal.

### Executable Support

The application can run both as a normal Python script and as a packaged executable.

At startup, it detects whether it is running as a frozen executable and resolves configuration and log paths relative to the executable location.

This allows the same application to function correctly when launched manually or configured to start automatically with Windows.

## 🚀 How to Use

### 1. Run the Executable

Navigate to:

```text
FileSorter.exe
```

and launch the application.

### 2. Configure the Application

Create `mapping.json` using the provided structure.

You can either:

- Rename `mapping_template.json` to `mapping.json`
- Create your own `mapping.json`

Make sure the configured directories exist and use valid Windows paths.

### 3. Add the Application to Windows Startup

To run the automation automatically when Windows starts, add `FileSorter.exe` to the Windows Startup folder.

### 4. Run the Python Version

Make sure Python is installed and install the required dependency:

```bash
pip install watchdog
```

Then run:

```bash
python file_sorter.py
```

## 🧠 Development & Engineering Learnings

This project began as a simple file-sorting script and gradually evolved through daily use.

Rather than designing every feature in advance, improvements were driven by real problems encountered while relying on the application as part of my normal workflow.

### Problem: Incomplete Downloads

Files were sometimes detected before downloads had finished.

**Solution:** Added temporary-extension filtering and file-stability detection.

### Problem: Indefinite Waiting

The original approach could remain inside an infinite loop while waiting for a file to become ready.

**Solution:** Changed the stability check to operate using fixed intervals and a required stability period.

### Problem: No Visibility Into Background Behavior

Because the application runs continuously, it was difficult to determine whether events were being handled correctly.

**Solution:** Added file-based logging for runtime events, warnings, and failures.

### Problem: Manual Execution

Running the Python script manually was inconvenient for a tool intended to automate file organization.

**Solution:** Packaged the application as a standalone `.exe` and designed it to work with Windows startup.

## 📌 Project Background

This was my **first programming project and first GitHub project**.

The project was created primarily as a practical personal utility rather than as a demonstration project. Because I use it regularly, its functionality has been shaped by real-world problems encountered during everyday use.

This resulted in an iterative development cycle:

```text
Build
  ↓
Use Daily
  ↓
Encounter a Problem
  ↓
Identify the Cause
  ↓
Implement a Solution
  ↓
Test in Real Usage
  ↓
Repeat
```

The project therefore evolved alongside my understanding of Python, filesystem operations, event-driven programming, logging, packaging, and application reliability.

## 📦 Requirements

- Python 3.x
- `watchdog`

Install the dependency with:

```bash
pip install watchdog
```