import os
import re

class JobBuilder:
    def __init__(self, config):
        self.config = config
        self.input_file = config.get("input_file")
        self.output_dir = config.get("output_dir", "FFVidOps_Converted")
        self.hardware = config.get("hardware", "cpu")
        self.cmd = [] # Re-initialized in build methods
        
        # Ensure output directory exists
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def build(self):
        """
        Returns a list of job dictionaries:
        [{'cmd': [...], 'output': 'path', 'desc': 'Extraction'}, ...]
        """
        jobs = []
        sub_action = self.config.get("subtitle_action", "keep")
        
        # 1. Extraction Job
        if sub_action == "extract":
            cmd, path = self._build_extraction_command()
            jobs.append({
                "cmd": cmd,
                "output": path,
                "desc": "Extracting Subtitles"
            })

        # 2. Main Processing Job
        # Determine if Main Job is needed
        # Condition: Are we ONLY extracting without wanting a video output?
        # User Logic: "This should only happen when there is no other task other than the subtitle extraction."
        # Meaning: If Video=Copy, Audio=KeepAll(Copy), Container=Original, we assume ONLY extraction.
        
        video_mode = self.config.get("video_mode", "copy")
        audio_keep = self.config.get("audio_keep_indexes")
        audio_codec = self.config.get("audio_codec", "copy")
        container = self.config.get("container")
        original_ext = os.path.splitext(self.input_file)[1].replace(".", "").lower()
        
        is_defaults = (
            video_mode == "copy" and
            audio_keep is None and
            audio_codec == "copy" and
            container == original_ext
        )
        
        # If we are extracting AND everything else is default -> Skip Main Job
        # Otherwise (even if extracting), run Main Job.
        if sub_action == "extract" and is_defaults:
            pass # Skip main job
        else:
            cmd, path = self._build_main_command()
            jobs.append({
                "cmd": cmd,
                "output": path,
                "desc": "Processing Media"
            })
            
        return jobs

    def _get_unique_path(self, path):
        if not os.path.exists(path):
            return path
        
        base, ext = os.path.splitext(path)
        
        # Check if it already has _n at the end
        match = re.search(r'_(\d+)$', base)
        if match:
            # If it has _n, we start counting from n+1
            prefix = base[:match.start()]
            counter = int(match.group(1)) + 1
        else:
            # Otherwise start with 1
            prefix = base
            counter = 1
            
        while True:
            new_path = f"{prefix}_{counter}{ext}"
            if not os.path.exists(new_path):
                return new_path
            counter += 1

    def _build_extraction_command(self):
        track_index = self.config.get("subtitle_extract_index")
        track_codec_name = self.config.get("subtitle_extract_codec", "unknown").lower()
        
        # --- SMART EXTENSION LOGIC (FIXED) ---
        if "ass" in track_codec_name or "ssa" in track_codec_name:
            ext = "ass"
        elif "pgs" in track_codec_name or "dvd" in track_codec_name:
            ext = "sup"  # Image-based subtitles
        elif "webvtt" in track_codec_name:
            ext = "vtt"
        else:
            # Default to .srt for 'subrip', 'mov_text', 'text', etc.
            # This covers the "Stranger Things" case (subrip).
            ext = "srt"
        # -------------------------------------
        
        filename = os.path.basename(self.input_file)
        name_no_ext = os.path.splitext(filename)[0]
        output_path = os.path.join(self.output_dir, f"{name_no_ext}_track{track_index}.{ext}")
        output_path = self._get_unique_path(output_path)

        cmd = ["ffmpeg", "-y", "-i", self.input_file]
        
        # Critical: If we default to .srt but the source is mov_text (MP4), 
        # 'copy' might fail. Safe approach for extraction is usually just copy, 
        # but if you face issues with MP4 sources, you might need '-c:s text' or similar.
        # For MKV (subrip/ass), 'copy' is perfect.
        cmd.extend(["-map", f"0:{track_index}", "-c:s", "copy", output_path])
        
        return cmd, output_path

    def _build_main_command(self):
        self.cmd = ["ffmpeg", "-y"] # Reset
        
        # 1. Inputs
        self.cmd.extend(["-i", self.input_file])
        
        sub_action = self.config.get("subtitle_action", "keep")
        if sub_action == "attach":
            sub_file = self.config.get("subtitle_attach_file")
            if sub_file:
                self.cmd.extend(["-i", sub_file])

        # 2. Video Mapping & Codec
        self.cmd.extend(["-map", "0:v"])
        self._add_video_codec()

        # 3. Audio Mapping & Codec
        self._add_audio()

        # 4. Subtitle Mapping & Codec
        self._add_subtitles()

        # 5. Output File
        output_ext = self.config.get("container", "mkv")
        filename = os.path.basename(self.input_file)
        name_no_ext = os.path.splitext(filename)[0]
        output_path = os.path.join(self.output_dir, f"{name_no_ext}.{output_ext}")
        output_path = self._get_unique_path(output_path)
        
        self.cmd.append(output_path)
        
        return self.cmd, output_path

    def _add_video_codec(self):
        mode = self.config.get("video_mode", "copy")
        
        if mode == "copy":
            self.cmd.extend(["-c:v", "copy"])
            return

        # Mapping of modes to quality values
        quality_map = {
            "h264_standard": 23,
            "h264_small": 28,
            "h265_standard": 28,
            "h265_small": 32
        }
        
        q = quality_map.get(mode, 23)

        if "h264" in mode:
            if self.hardware == "nvidia":
                self.cmd.extend(["-c:v", "h264_nvenc", "-rc", "vbr", "-cq", str(q), "-preset", "p4"])
            elif self.hardware == "intel":
                self.cmd.extend(["-vaapi_device", "/dev/dri/renderD128", "-vf", "format=nv12,hwupload", "-c:v", "h264_vaapi", "-global_quality", str(q)])
            else: # CPU
                self.cmd.extend(["-c:v", "libx264", "-crf", str(q), "-preset", "medium"])
        
        elif "h265" in mode:
            if self.hardware == "nvidia":
                self.cmd.extend(["-c:v", "hevc_nvenc", "-rc", "vbr", "-cq", str(q), "-preset", "p4"])
            elif self.hardware == "intel":
                self.cmd.extend(["-vaapi_device", "/dev/dri/renderD128", "-vf", "format=nv12,hwupload", "-c:v", "hevc_vaapi", "-global_quality", str(q)])
            else: # CPU
                self.cmd.extend(["-c:v", "libx265", "-crf", str(q), "-preset", "medium"])

    def _add_audio(self):
        keep_indexes = self.config.get("audio_keep_indexes") # List of integers
        
        if keep_indexes is None:
            # Keep All
            self.cmd.extend(["-map", "0:a?"])
        else:
            # Whitelist
            for idx in keep_indexes:
                self.cmd.extend(["-map", f"0:{idx}"])
        
        # Audio Codec
        codec = self.config.get("audio_codec", "copy")
        if codec == "copy":
            self.cmd.extend(["-c:a", "copy"])
        else:
            self.cmd.extend(["-c:a", codec])

    def _add_subtitles(self):
        action = self.config.get("subtitle_action", "keep")
        container = self.config.get("container", "mkv").lower()
        
        # Mapping
        if action == "remove_all":
            self.cmd.extend(["-map", "-0:s"])
            return 
        
        elif action == "remove_specific":
            self.cmd.extend(["-map", "0:s?"]) # Include all initially
            remove_indexes = self.config.get("subtitle_remove_indexes", [])
            for idx in remove_indexes:
                self.cmd.extend(["-map", f"-0:{idx}"])
        
        elif action == "attach":
            self.cmd.extend(["-map", "0:s?"]) 
            self.cmd.extend(["-map", "1:0"])
        
        else: # keep or extract (if main job runs for extract, we keep default behavior)
            self.cmd.extend(["-map", "0:s?"])

        # Codec
        if container in ["mp4", "m4v", "mov"]:
            self.cmd.extend(["-c:s", "mov_text"])
        else:
            self.cmd.extend(["-c:s", "copy"])
