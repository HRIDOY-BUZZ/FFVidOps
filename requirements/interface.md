# FFVidOps: Interface Design & Menu Layout

### 1. Startup & Dependency Check (Automatic)

*(This happens instantly on launch. User only sees if something is missing.)*

```text
[Setup] Checking dependencies...
[Setup] FFmpeg found.
[Setup] Python libraries found.
Launch!

```

### 2. File Selection (Splash Screen)

*Goal: Clean entry point.*

```text
========================================
         FFVIDOPS v2.1
   Linux FFmpeg Automation Suite
========================================

[?] Select a video file:
 > [DIR]  ../
   [FILE] House.of.the.Dragon.S02E01.mkv
   [FILE] The.Matrix.1999.mp4
   [FILE] vacation_footage.avi

```

### 3. The Scanner (Visual Feedback)

*Goal: Inform the user what is inside the file before they make choices.*

```text
Scanning House.of.the.Dragon.S02E01.mkv...

Found Media Tracks:
• Video: H.264 (1080p, High Profile)
• Audio 1: English (AAC, 5.1 Surround)
• Audio 2: Commentary (AC3, Stereo)
• Subtitle 1: English (SRT)
• Subtitle 2: French (ASS)

```

### 4. The Configuration Menu (Interactive Steps)

**Step A: Video Strategy**

```text
[?] Convert Video Codec? (y/N)
 > No

[If Yes]:
[?] Target Codec:
 > H.264 (Standard Compatibility)
   H.265 (High Efficiency / 50% Smaller)

```

**Step B: Audio Selection**

```text
[?] Select Audio Tracks to KEEP (Space to toggle):
 [x] Track 1: English (AAC)
 [ ] Track 2: Commentary (AC3)  <-- User unchecks this to remove it

```

**Step C: Subtitle Operations**

```text
[?] Subtitle Action:
 > Keep Existing (Do Nothing)
   Attach External File (.srt/.ass)
   Extract Subtitle to File
   Remove Specific Subtitles
   Remove ALL Subtitles

[If 'Attach' selected]:
   [?] Select Subtitle File: [FILE] my_subtitle.srt

[If 'Extract' selected]:
   [?] Select Track to Extract:
      Track 1: English (SRT)
    > Track 2: French (ASS)

[If 'Remove Specific' selected]:
   [?] Select Tracks to REMOVE:
    [ ] Track 1: English (SRT)
    [x] Track 2: French (ASS)

```

**Step D: Output Container**

```text
[?] Output Container:
 > MKV (Matroska)
   MP4 (Universal)

```

### 5. The Launchpad (Review & Confirmation)

*Goal: Prevent mistakes before the heavy processing starts.*

```text
--- JOB SUMMARY ---
Input:  House.of.the.Dragon.S02E01.mkv
Output: converted/House.of.the.Dragon.S02E01.mkv

Actions:
[Video] Copy Stream (No Re-encode)
[Audio] Keep Track 1 (English) only
[Subs]  Extract Track 2 to .ass file
[Cont]  Keep as MKV

[?] Run this job now? (Y/n)
 > Yes

```

### 6. Execution (Progress)

*Goal: Visual feedback that work is happening.*

```text
Processing...
[====================================] 100%
Done! File saved to: /home/user/videos/converted/House.of.the.Dragon.S02E01.mkv

```