# FFVidOps (FFmpeg Video Operations)

**FFVidOps** is a professional Terminal User Interface (TUI) for Linux that simplifies complex video processing tasks. Built on top of the powerful **FFmpeg** engine, it allows users to convert video codecs, manage audio tracks, and manipulate subtitles without ever needing to memorize a command-line flag.

## 🚀 Features

*   **🖥️ User-Friendly Interface:** Navigate files and options using a modern, interactive menu system.
*   **⚡ Hardware Acceleration:** Automatically detects **Nvidia (NVENC)** and **Intel (QuickSync/VAAPI)** GPUs to speed up conversion by up to 500%. Falls back to CPU safely if no GPU is found.
*   **🔊 Audio Management:** Simply check the audio tracks you want to **Keep**. Unchecked tracks are automatically removed.
*   **📝 Subtitle Suite:**
    *   **Attach:** Embed external `.srt` or `.ass` files.
    *   **Extract:** Save internal subtitles to separate files (auto-detects format).
    *   **Remove:** Scrub specific or all subtitles from a file.
*   **🛡️ Non-Destructive:** Your original files are **never** touched. All output is saved to a separate `converted/` directory.
*   **📦 Smart Containers:** Supports MKV (default) and MP4 (with automatic subtitle compatibility conversion).

## 📋 Requirements

*   **OS:** Linux (Ubuntu/Debian, Arch, Fedora, OpenSUSE)
*   **Python:** Version 3.8 or higher.
*   **FFmpeg:** (Optional) The app will attempt to install it automatically if missing.

## 🛠️ Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/hridoy/FFVidOps.git
    cd FFVidOps
    ```

2.  **Make the script executable (Optional):**
    ```bash
    chmod +x main.py
    ```

## ▶️ Usage

Simply run the main python script.

```bash
python3 main.py
```

### First Run
On the very first launch, FFVidOps will perform a **System Health Check**:
1.  It checks for **FFmpeg**. If missing, it will ask for `sudo` permission to install it via your package manager (apt, pacman, dnf, etc.).
2.  It checks for required Python libraries (`InquirerPy`, `rich`). If missing, it installs them via `pip`.

### Operating the App

1.  **File Selection:** Use the arrow keys to navigate directories and `Enter` to select a video file.
2.  **Scanning:** The app analyzes the file and displays the video codec, audio languages, and subtitle tracks found.
3.  **Configuration:**
    *   **Video:** Choose to "Copy" (instant) or "Convert" (H.264/H.265).
    *   **Audio:** Press `Space` to toggle the tracks you want to **KEEP**.
    *   **Subtitles:** Choose to Keep, Attach, Extract, or Remove.
    *   **Container:** Select MKV or MP4.
4.  **Review & Run:** A summary screen will show you exactly what will happen. Confirm to start the job.

## 📂 Project Structure

*   `main.py`: The entry point and UI logic.
*   `builder.py`: Constructs the FFmpeg command based on your choices.
*   `scanner.py`: Analyzes input files using `ffprobe`.
*   `hardware.py`: Detects GPU capabilities.
*   `dependencies.py`: Manages system installation and setup.

## 🤝 Contributing

Feel free to submit issues or pull requests. The core logic is separated into `builder.py` to make adding new FFmpeg features easy.

## 📄 License

This project is open-source.
