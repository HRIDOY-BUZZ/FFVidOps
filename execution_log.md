# FFVidOps Execution Log

## 1. Requirement Analysis
I began by reading the detailed requirement files provided in the `requirements/` directory.
- `building.md`: Detailed the exact FFmpeg flags and logic for video/audio/subtitle operations.
- `commands.md`: Listed the specific system commands for dependencies and hardware detection.
- `interface.md`: Described the TUI layout and flow.
- `keypoints.md`: Highlighted critical safety features like non-destructive output and hardware fallback.

## 2. Architecture Design
Based on the requirements, I designed a modular Python application:
- **`dependencies.py`**: Handles environment setup (ffmpeg, python libs).
- **`hardware.py`**: Detects GPU capabilities (Nvidia/Intel).
- **`scanner.py`**: Wraps `ffprobe` to analyze input files.
- **`builder.py`**: A dedicated class to construct the complex FFmpeg commands.
- **`main.py`**: The entry point containing the TUI logic using `InquirerPy` and `rich`.

## 3. Implementation Steps

### Step A: Dependency Management (`dependencies.py`)
- Implemented `check_deps()` to verify `ffmpeg` presence.
- Added logic to detect the Linux distribution (Ubuntu, Arch, Fedora, OpenSUSE) and run the appropriate `sudo` install command if missing.
- Added a check for Python libraries (`InquirerPy`, `rich`) and an auto-installer using `pip`.

### Step B: Hardware Detection (`hardware.py`)
- Implemented `check_nvidia()` using `nvidia-smi`.
- Implemented `check_intel()` by looking for `/dev/dri/renderD128`.
- Created a simple `detect_hardware()` function to return the acceleration mode.

### Step C: File Scanning (`scanner.py`)
- Used `subprocess` to call `ffprobe` with `-print_format json`.
- Implemented JSON parsing to extract stream details (codecs, languages, indexes) for the menu system.

### Step D: Command Builder (`builder.py`)
- Created the `JobBuilder` class.
- **Video Logic**: Implemented switches for `libx264` vs `h264_nvenc` vs `h264_vaapi` based on the hardware flag.
- **Audio Logic**: Implemented the "Whitelist" strategy (mapping only selected tracks).
- **Subtitle Logic**: Implemented complex mapping for "Attach" (External), "Extract" (Separate run), and "Remove" (Negative mapping).
- **MP4 Safety**: Added logic to convert subtitles to `mov_text` if MP4 container is selected.

### Step E: User Interface (`main.py`)
- **Deferred Imports**: Solved the issue where `main.py` would crash if libraries weren't installed yet by moving imports inside `load_ui_libs()`.
- **File Picker**: Created a navigational file selection menu.
- **Progress Bar**: Implemented a real-time progress bar by parsing the `time=HH:MM:SS` output from FFmpeg's stdout/stderr and calculating the percentage against the total duration from `scanner.py`.
- **Safety**: Added a confirmation step and ensured the output directory (`converted/`) is always created.

## 4. Final Verification
- Verified that all flags from `building.md` are correctly implemented in `builder.py`.
- Verified the TUI flow matches `interface.md`.
- Ensured the "Safe-Save" mechanism (never overwriting input) is active.
