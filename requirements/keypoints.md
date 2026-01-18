### **1. Critical Failsafes (Safety Mechanisms)**

These mechanisms ensure the application doesn't crash or damage user data.

* **The Dependency Bootstrapper (The "Requirement Check"):**
* **What it is:** A dedicated module (`dependencies.py`) that runs *before* the main application loads.
* **The Failsafe:** It solves the "Import Paradox." You cannot import a library (like `InquirerPy`) to check if it exists, because the script will crash immediately if it's missing. This module uses standard Python libraries to check the environment and installs missing tools automatically using the system package manager (`apt`, `pacman`, etc.) or `pip`.


* **Non-Destructive Output (The "Safe-Save"):**
* **The Failsafe:** The application is strictly forbidden from overwriting the input file.
* **Implementation:** It automatically creates a subdirectory named `converted/` and saves all output there. If a file with the same name exists in `converted/`, FFmpeg is instructed to overwrite *that* copy, never the original source master.


* **Hardware Fallback Protocol:**
* **The Failsafe:** Preventing encoding crashes on unsupported hardware.
* **Implementation:** The `detect_hardware()` function validates the physical presence of a GPU (checking `/dev/dri` or `nvidia-smi`). If the hardware isn't physically found, the app silently falls back to CPU encoding (`libx264`), ensuring the job finishes even if it takes longer.


* **Subtitle Extension Locking:**
* **The Failsafe:** Preventing format corruption.
* **Implementation:** When extracting subtitles, the app checks the codec first. It forces `.ass` extension for ASS/SSA streams and `.srt` for SubRip streams. This prevents the user from accidentally saving an image-based subtitle (PGS) as a text file, which would result in an unusable 0kb file.


* **Audio "Whitelist" Logic:**
* **The Failsafe:** Preventing accidental silence.
* **Implementation:** Instead of asking what to *delete*, the app asks what to *keep*. This psychological switch prevents users from accidentally deleting the main audio track by "double negative" logic (e.g., "Don't remove English").



### **2. Architectural Keypoints (Core Design)**

These are the "Smart Features" that make the app feel professional and robust.

* **JSON-Based Scanning:**
* **The Keypoint:** Instead of reading the raw text output of `ffprobe` (which changes format often), the app uses `-print_format json`. This provides a structured, error-proof dictionary of every stream, ensuring reliable parsing regardless of the filename or metadata weirdness.


* **The "Builder" Pattern:**
* **The Keypoint:** Logic separation. The User Interface (`main.py`) never touches FFmpeg directly. It collects data and passes it to `builder.py`. This separation makes it easy to add new features (like a new codec) without breaking the menu system.


* **Visual Feedback Loop:**
* **The Keypoint:** Using the `rich` library to verify user actions.
* **Implementation:** Before running the potentially long command, the app displays the generated command string and the output path. This "Confirmation Step" allows the user to catch mistakes (like selecting the wrong container) before committing to a 30-minute render.


* **Stream Copy (Remuxing) Default:**
* **The Keypoint:** Speed optimization.
* **Implementation:** Unless the user explicitly asks to *convert* a video, the default action is always `-c copy`. This respects the user's time, processing files in seconds rather than minutes whenever possible.