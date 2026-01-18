import os

class JobBuilder:
    def __init__(self, config):
        self.config = config
        self.cmd = ["ffmpeg", "-y"] # Always overwrite output in converted/ folder
        self.input_file = config.get("input_file")
        self.output_dir = config.get("output_dir", "converted")
        self.hardware = config.get("hardware", "cpu")
        
        # Ensure output directory exists
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

    def build(self):
        # 1. Inputs
        self.cmd.extend(["-i", self.input_file])
        
        sub_action = self.config.get("subtitle_action", "keep")
        if sub_action == "attach":
            sub_file = self.config.get("subtitle_attach_file")
            if sub_file:
                self.cmd.extend(["-i", sub_file])

        # Special Case: Extraction (runs separately, but here we might just build the command)
        if sub_action == "extract":
            return self._build_extraction_command()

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
        
        self.cmd.append(output_path)
        
        return self.cmd, output_path

    def _build_extraction_command(self):
        # -map 0:[INDEX] -c:s copy [OUTPUT].ass
        track_index = self.config.get("subtitle_extract_index")
        track_codec_name = self.config.get("subtitle_extract_codec", "ass") # 'ass' or 'srt' or other
        
        # Smart Extension
        ext = "ass"
        if "srt" in track_codec_name.lower():
            ext = "srt"
        elif "ass" in track_codec_name.lower() or "ssa" in track_codec_name.lower():
            ext = "ass"
        
        filename = os.path.basename(self.input_file)
        name_no_ext = os.path.splitext(filename)[0]
        output_path = os.path.join(self.output_dir, f"{name_no_ext}_track{track_index}.{ext}")

        # Reset command for extraction
        cmd = ["ffmpeg", "-y", "-i", self.input_file]
        cmd.extend(["-map", f"0:{track_index}", "-c:s", "copy", output_path])
        
        return cmd, output_path

    def _add_video_codec(self):
        mode = self.config.get("video_mode", "copy")
        
        if mode == "copy":
            self.cmd.extend(["-c:v", "copy"])
            return

        # Hardware acceleration flags
        if mode == "convert_h264":
            if self.hardware == "nvidia":
                self.cmd.extend(["-c:v", "h264_nvenc"])
            elif self.hardware == "intel":
                self.cmd.extend(["-vaapi_device", "/dev/dri/renderD128", "-vf", "format=nv12,hwupload", "-c:v", "h264_vaapi"])
            else: # CPU
                self.cmd.extend(["-c:v", "libx264", "-crf", "23", "-preset", "medium"])
        
        elif mode == "convert_h265":
            if self.hardware == "nvidia":
                self.cmd.extend(["-c:v", "hevc_nvenc"])
            elif self.hardware == "intel":
                self.cmd.extend(["-vaapi_device", "/dev/dri/renderD128", "-vf", "format=nv12,hwupload", "-c:v", "hevc_vaapi"])
            else: # CPU
                self.cmd.extend(["-c:v", "libx265", "-crf", "28", "-preset", "medium"])

    def _add_audio(self):
        keep_indexes = self.config.get("audio_keep_indexes") # List of integers
        
        if keep_indexes is None:
            # If logic implies "Keep All" (Default)
            self.cmd.extend(["-map", "0:a?"])
        else:
            # "Whitelist Strategy"
            for idx in keep_indexes:
                self.cmd.extend(["-map", f"0:{idx}"])
        
        self.cmd.extend(["-c:a", "copy"])

    def _add_subtitles(self):
        action = self.config.get("subtitle_action", "keep")
        container = self.config.get("container", "mkv").lower()
        
        # Mapping
        if action == "remove_all":
            self.cmd.extend(["-map", "-0:s"])
            return # No codec needed if removed (actually -map -0:s ensures no subs)
        
        elif action == "remove_specific":
            # Map all EXCEPT removed. 
            # This is tricky with FFmpeg map syntax if we want to say "All except X, Y".
            # FFmpeg doesn't have "map all except". We have to map specific or map all and negative map specific?
            # Negative mapping works: -map 0:s -map -0:s:0 ...
            # Let's try: Map all subs first, then negative map specific?
            # Actually, the safest way is to Map the ones we KEEP, like Audio.
            # But the UI says "Select Tracks to REMOVE".
            # So we need the list of ALL sub indexes, and we map those NOT in the remove list.
            # The builder needs to know available tracks to do positive mapping?
            # Or we use negative mapping: `-map 0:s` (include all) then `-map -0:3` (exclude track 3).
            # FFmpeg order matters.
            self.cmd.extend(["-map", "0:s?"]) # Include all initially
            remove_indexes = self.config.get("subtitle_remove_indexes", [])
            for idx in remove_indexes:
                self.cmd.extend(["-map", f"-0:{idx}"])
        
        elif action == "attach":
            # Map all internal (default behavior) + External
            self.cmd.extend(["-map", "0:s?"]) 
            # External file is input 1
            self.cmd.extend(["-map", "1:0"])
        
        else: # keep (default)
            self.cmd.extend(["-map", "0:s?"])

        # Codec
        if container in ["mp4", "m4v", "mov"]:
            self.cmd.extend(["-c:s", "mov_text"])
        else:
            self.cmd.extend(["-c:s", "copy"])

