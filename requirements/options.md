### **1. Video Processing Options**

* **Convert Video Codec:**
* **H.264 (AVC):** Standard compatibility mode (best for older TVs/devices).
* **H.265 (HEVC):** High-efficiency mode (best for saving space, ~50% smaller files).


* **Hardware Acceleration (Auto-Detect):**
* **Nvidia NVENC:** Automatically used if an Nvidia GPU is detected.
* **Intel QSV (VAAPI):** Automatically used if an Intel iGPU is detected.
* **CPU Fallback:** Automatically used if no GPU is found.


* **Copy Mode (Pass-through):** If no conversion is selected, the video stream is copied bit-for-bit (instant speed, no quality loss).

### **2. Audio Management Options**

* **Track Selection (Whitelist):**
* Users see a list of all available audio tracks (e.g., "Track 1: English", "Track 2: Japanese").
* Users check the box for tracks they want to **KEEP**.
* Unchecked tracks are automatically removed.


* **Audio Copy:** All kept audio tracks are copied (`-c:a copy`) to preserve original quality (DTS, Dolby, etc.).

### **3. Subtitle Management Options**

* **Keep Existing:** Preserves all internal subtitles as they are.
* **Attach External:** allows the user to select a local `.srt` or `.ass` file and embed it into the video.
* **Extract to File:** Allows the user to select an internal track and save it as a separate file.
* *Smart Logic:* Automatically saves as `.ass` (for styled anime subs) or `.srt` (for text subs) to prevent formatting errors.


* **Remove Specific:** Allows the user to select specific tracks to delete (e.g., removing a "Signs & Songs" track).
* **Remove All:** Completely strips the video file of all subtitle streams.

### **4. Container (Format) Options**

* **MKV (Matroska):** The default container. Supports all video/audio/subtitle codecs.
* **MP4:** The universal container.
* *Smart Logic:* If MP4 is selected, incompatible subtitle formats (like ASS) are automatically converted to `mov_text` or ignored to ensure the file plays correctly.



### **5. System & Safety Options**

* **Dependency Check (Self-Healing):** On startup, the app checks for `ffmpeg`, `InquirerPy`, and `rich`. If missing, it installs them automatically.
* **Non-Destructive Output:** The app never overwrites the original file. It creates a `converted/` subfolder and places the new file there.
* **Batch Processing (Future Proofing):** The architecture allows for processing multiple files in the future (currently single file selection).