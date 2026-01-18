## Building:

### Part 1: Functional Options List (The Capabilities)

This is the "Logic" layer. It details what happens behind the scenes for each option.

#### **1. Video Processing**

* **Convert Codec:**
* **Option A: H.264 (AVC):** The standard compatibility mode. Best for older TVs and playback on any device.
* **Option B: H.265 (HEVC):** The high-efficiency mode. Creates files 50% smaller with the same quality.
* **Hardware Acceleration (Auto-Pilot):** The app silently checks for `Nvidia NVENC` or `Intel QuickSync`.
* *If found:* It uses the GPU for blazing-fast conversion.
* *If missing:* It falls back to the CPU automatically.


* **Copy Mode (Default):** If the user selects nothing, the video stream is "copied" (remuxed) bit-for-bit. No quality loss, instant processing.

#### **2. Audio Management**

* **Track Selection (Whitelist Strategy):** Instead of asking what to *delete*, the app asks what to *keep*.
* *Logic:* User sees a list of all tracks (e.g., "English", "Japanese", "Commentary"). They check the boxes for English and Japanese. The app automatically discards the unchecked "Commentary" track.


* **Codec Policy:** The audio is always **copied** (`-c:a copy`) to preserve the original surround sound (DTS/Dolby) without degrading quality.

#### **3. Subtitle Management**

* **Attach (Add):** Takes an external `.srt` or `.ass` file and embeds it into the video container.
* **Extract (Save):** Pulls an internal subtitle track out of the video and saves it to a file.
* *Smart Extension:* Automatically detects if the track is Anime style (`.ass`) or Text style (`.srt`) and saves it with the correct extension to prevent formatting errors.


* **Remove Specific:** Allows the user to uncheck specific subtitle tracks (e.g., removing "Signs & Songs" tracks).
* **Remove All:** A "Nuke" option to strip the file of all subtitle data.

#### **4. Container Logic**

* **MKV (Matroska):** The default. Supports all subtitle formats and audio types.
* **MP4:** The universal format. If selected, the app automatically converts complex subtitles to `mov_text` to ensure they play on Apple devices/Game Consoles.

---