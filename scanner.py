import subprocess
import json
import sys

def scan_file(filepath):
    """
    Analyzes the video file using ffprobe and returns a dictionary.
    """
    cmd = [
        "ffprobe",
        "-v", "quiet",
        "-print_format", "json",
        "-show_streams",
        "-show_format",
        filepath
    ]
    
    print(f"Scanning {os.path.basename(filepath)}...", end="\r") # Simple feedback
    
    try:
        result = subprocess.check_output(cmd, stderr=subprocess.STDOUT)
        data = json.loads(result)
        return data
    except subprocess.CalledProcessError as e:
        print(f"\n[Error] Failed to scan file: {filepath}")
        return None
    except json.JSONDecodeError:
        print(f"\n[Error] Failed to parse analysis data for: {filepath}")
        return None

import os
