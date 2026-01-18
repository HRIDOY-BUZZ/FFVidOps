# FFVidOps: The FFmpeg Made Easy

**FFVidOps** is a powerful yet lightweight Terminal User Interface (TUI) designed to make video processing on Linux effortless. While the underlying engine, FFmpeg, is the industry standard for media manipulation, its command-line syntax is notoriously complex and difficult to memorize. FFVidOps bridges this gap, offering a professional, visual menu system that allows users to perform advanced media tasks without typing a single line of code.

The application serves as a comprehensive "Swiss Army Knife" for video files. Its core philosophy is **automation and intelligence**. When launched, the app automatically runs a self-diagnostic check to ensure all necessary dependencies are installed. It then scans your hardware to detect Nvidia or Intel GPUs, silently enabling hardware acceleration to speed up video conversion by up to 500%.

**Key Capabilities Include:**

* **Smart Conversion:** Easily switch between H.264 (compatibility) and H.265 (efficiency) codecs.
* **Audio Management:** View a clear list of audio tracks and simply check the boxes for the ones you wish to keep, removing unwanted languages or commentary instantly.
* **Subtitle Suite:** Attach external subtitles (`.srt`/`.ass`), extract internal tracks to files, or scrub files clean of unwanted captions.
* **Non-Destructive Workflow:** All processed files are saved to a separate `converted/` directory, ensuring your original media remains safe.

FFVidOps is built for Linux users who value the speed of the command line but demand the ease of a modern interface. It transforms complex media engineering into a simple, interactive checklist.