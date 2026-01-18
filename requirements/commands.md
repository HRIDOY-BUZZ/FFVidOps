### 1. Dependency & Setup (`dependencies.py`)

*These commands run on the very first launch to ensure the system is ready.*

* `sudo apt-get update`
* **Context:** Debian/Ubuntu setup. **Why:** Updates package lists to ensure the latest FFmpeg version is found.


* `sudo apt-get install -y ffmpeg`
* **Context:** Debian/Ubuntu setup. **Why:** Installs the core FFmpeg binary if missing.


* `sudo pacman -S --noconfirm ffmpeg`
* **Context:** Arch Linux setup. **Why:** Installs FFmpeg on Arch-based systems.


* `sudo dnf install -y ffmpeg`
* **Context:** Fedora/RHEL setup. **Why:** Installs FFmpeg on Fedora-based systems.


* `sudo zypper install -y ffmpeg`
* **Context:** OpenSUSE setup. **Why:** Installs FFmpeg on OpenSUSE systems.


* `[sys.executable] -m pip install InquirerPy rich`
* **Context:** Python Library setup. **Why:** Installs the required TUI libraries using the running Python environment.



### 2. Hardware Detection (`hardware.py`)

*These commands probe the physical hardware to decide on acceleration.*

* `nvidia-smi`
* **Context:** GPU Detection. **Why:** Checks if the Nvidia System Management Interface responds (confirms Nvidia GPU presence).


* `ls /dev/dri/renderD128` (Internal Python check)
* **Context:** GPU Detection. **Why:** Checks for the presence of the Intel VAAPI render node file.



### 3. File Scanning (`scanner.py`)

*This command analyzes the video before you see the menu.*

* `ffprobe -v quiet -print_format json -show_streams -show_format [INPUT_FILE]`
* **Context:** File Analysis. **Why:** Returns a strict JSON dictionary describing every audio, video, and subtitle track.



### 4. Job Construction (`builder.py`)

*These are the specific FFmpeg flags (command fragments) the app assembles to build the final job.*

#### **Core Flags**

* `-y`
* **Context:** Global execution. **Why:** Forces FFmpeg to overwrite the output file (useful since we output to a specific `converted/` folder).


* `-i [INPUT_FILE]`
* **Context:** Input definition. **Why:** Specifies the master video file to be processed.



#### **Video Encoding Flags**

* `-c:v copy`
* **Context:** Default Mode. **Why:** Copies video stream directly without re-encoding (instant speed).


* `-c:v libx264 -crf 23 -preset medium`
* **Context:** CPU H.264 Conversion. **Why:** Standard software encoding for compatibility.


* `-c:v libx265 -crf 28 -preset medium`
* **Context:** CPU H.265 Conversion. **Why:** High-efficiency software encoding for file size reduction.


* `-c:v h264_nvenc`
* **Context:** Nvidia GPU H.264. **Why:** Uses the Nvidia hardware encoder for H.264.


* `-c:v hevc_nvenc`
* **Context:** Nvidia GPU H.265. **Why:** Uses the Nvidia hardware encoder for H.265.


* `-vaapi_device /dev/dri/renderD128 -vf format=nv12,hwupload -c:v h264_vaapi`
* **Context:** Intel GPU H.264. **Why:** Initializes the VAAPI device and uploads frames to GPU memory for H.264 encoding.


* `-vaapi_device /dev/dri/renderD128 -vf format=nv12,hwupload -c:v hevc_vaapi`
* **Context:** Intel GPU H.265. **Why:** Initializes the VAAPI device and uploads frames to GPU memory for H.265 encoding.



#### **Audio Management Flags**

* `-map 0:v`
* **Context:** Stream Selection. **Why:** Explicitly selects the video track from input #0 to ensure it isn't lost.


* `-map 0:[INDEX]`
* **Context:** Audio Whitelist. **Why:** Maps a specific audio track (e.g., Track 2) that the user checked in the menu.


* `-map 0:a?`
* **Context:** Audio Default. **Why:** Maps all available audio tracks (The `?` prevents errors if no audio exists).


* `-c:a copy`
* **Context:** Audio Codec. **Why:** Copies audio bit-for-bit (Passthrough) to preserve original quality.



#### **Subtitle Management Flags**

* `-i [SUB_FILE]`
* **Context:** Subtitle Attachment. **Why:** Adds an external `.srt` or `.ass` file as a second input (Input #1).


* `-map 1:0`
* **Context:** Subtitle Attachment. **Why:** Maps the first stream from the external subtitle file (Input #1) into the output.


* `-map -0:s`
* **Context:** Subtitle Removal. **Why:** Negative mapping; tells FFmpeg to exclude all subtitle streams from the output.


* `-map 0:s?`
* **Context:** Subtitle Default. **Why:** Keeps all existing subtitles if the user takes no action.


* `-c:s copy`
* **Context:** Subtitle Codec (MKV). **Why:** Copies subtitle data directly (needed for .ass styling).


* `-c:s mov_text`
* **Context:** Subtitle Codec (MP4). **Why:** Converts subtitles to the only text format MP4 containers allow.



#### **Extraction Flags (Special Case)**

* `-map 0:[INDEX] -c:s copy [OUTPUT].ass`
* **Context:** Subtitle Extraction. **Why:** Saves a specific internal subtitle track to a separate external file.