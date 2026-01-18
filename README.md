# FFVidOps (v0.8)

**FFVidOps** is a powerful Terminal User Interface (TUI) for Linux designed to simplify advanced video processing tasks. Built by **HRIDOY-BUZZ**, it wraps the complexity of **FFmpeg** into a clean, interactive dashboard, allowing you to convert codecs, manage audio/subtitles, and process media files without typing a single command-line flag.

## 🚀 Features

### 🖥️ Interactive Dashboard
*   **Job Dashboard:** A split-view interface showing your **Source File Details** side-by-side with your **Target Configuration**.
*   **Sequential Processing:** Handles complex tasks (like extracting subtitles AND converting video) as separate, sequential jobs with real-time feedback.
*   **Smart Navigation:** Edit video, audio, or subtitle settings in any order before running the job.

### ⚡ Video & Performance
*   **Hardware Acceleration:** Automatically detects **Nvidia (NVENC)** and **Intel (QuickSync/VAAPI)** GPUs.
    *   *Falls back to CPU safely if no GPU is found.*
*   **Smart Codecs:**
    *   **H.264 / H.265 (Standard):** Maintains high visual quality.
    *   **H.264 / H.265 (Compressed):** Optimized for smaller file sizes.
    *   **Copy Mode:** Instant stream copying (no re-encoding).

### 🔊 Audio Suite
*   **Track Selection:** "Keep All" or select specific audio tracks to preserve.
*   **Codec Conversion:** Convert audio to **AAC** (Universal), **MP3**, or **AC3** (Dolby), or just **Copy** the original stream.

### 📝 Subtitle Management
*   **Extract:** Pull internal subtitles out to separate `.srt` or `.ass` files.
*   **Attach:** Embed external subtitle files into your video.
*   **Remove:** Scrub specific or all subtitle tracks from the file.

### 🛡️ Safety & Reliability
*   **Non-Destructive:** Never overwrites your original file.
*   **Dedicated Output:** Creates a `FFVidOps_Converted` folder in the source directory.
*   **Smart Naming:** Automatically appends `_1`, `_2`, etc., if an output file already exists to prevent accidental data loss.
*   **Real-Time ETA:** Progress bars with time elapsed and estimated time remaining for media processing.

## 📋 Requirements

*   **OS:** Linux (Debian, Ubuntu, Arch, Fedora, OpenSUSE)
*   **Python:** Version 3.8 or higher.
*   **FFmpeg:** The app will attempt to install it automatically if missing.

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

### First Run (Auto-Setup)
On the very first launch, FFVidOps performs a self-check:
1.  **Dependencies:** It checks for `ffmpeg`. If missing, it will ask for your permission (and `sudo` password) to install it via your system package manager.
2.  **Libraries:** It checks for required Python libraries (`InquirerPy`, `rich`).
    *   *Note:* If your system manages python packages externally (like newer Debian/Ubuntu), it will automatically create a local virtual environment (`.venv`) and restart itself inside it.

### Workflow

1.  **File Selection:** Browse your directories and select a video file.
2.  **The Dashboard:** Review the file's current streams (Source) and your planned settings (Target).
3.  **Configuration:** Use the menu to tweak:
    *   **Video:** Codec & Compression.
    *   **Audio:** Tracks & Codec.
    *   **Subtitles:** Actions (Keep/Extract/Remove/Attach).
    *   **Container:** MKV, MP4, or Keep Original.
4.  **Run:** Execute the job. Watch the progress bar (with ETA) and see the location of generated files immediately upon completion.
5.  **Loop:** Press any key to return to the file selector for your next task.

## 📂 Output

All processed files are saved in:
`[Source_Directory]/FFVidOps_Converted/`

## 🤝 Contributing

Created by **HRIDOY-BUZZ**.
Feel free to modify `builder.py` to add new FFmpeg recipes or `main.py` to enhance the UI.

## 📄 License

This project is open-source.