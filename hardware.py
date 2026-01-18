import subprocess
import os

def check_nvidia():
    """Checks for Nvidia GPU via nvidia-smi."""
    try:
        # We redirect stdout/stderr to devnull to keep it clean if checking silently
        subprocess.check_call(["nvidia-smi"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False

def check_intel():
    """Checks for Intel iGPU via /dev/dri/renderD128."""
    return os.path.exists("/dev/dri/renderD128")

def detect_hardware():
    """Returns 'nvidia', 'intel', or 'cpu'."""
    if check_nvidia():
        return "nvidia"
    if check_intel():
        return "intel"
    return "cpu"

if __name__ == "__main__":
    print(f"Detected Hardware: {detect_hardware()}")
