import shutil
import subprocess
import sys
import platform
import os
import importlib.util

def check_command(cmd):
    return shutil.which(cmd) is not None

def get_distro():
    try:
        with open("/etc/os-release") as f:
            for line in f:
                if line.startswith("ID="):
                    return line.split("=")[1].strip().strip('"')
    except FileNotFoundError:
        return "unknown"

def install_ffmpeg():
    print("[Setup] FFmpeg not found. Attempting to install...")
    distro = get_distro()
    
    commands = {
        "ubuntu": "sudo apt-get update && sudo apt-get install -y ffmpeg",
        "debian": "sudo apt-get update && sudo apt-get install -y ffmpeg",
        "arch": "sudo pacman -S --noconfirm ffmpeg",
        "fedora": "sudo dnf install -y ffmpeg",
        "opensuse": "sudo zypper install -y ffmpeg",
        "opensuse-leap": "sudo zypper install -y ffmpeg",
        "opensuse-tumbleweed": "sudo zypper install -y ffmpeg"
    }

    cmd = commands.get(distro)
    if not cmd:
        # Fallback for likes of Linux Mint, Pop!_OS etc which are ubuntu based usually
        # But for now, if unknown, we warn.
        if os.path.exists("/etc/debian_version"):
             cmd = "sudo apt-get update && sudo apt-get install -y ffmpeg"
        else:
            print(f"[Error] Could not determine package manager for distro: {distro}. Please install FFmpeg manually.")
            sys.exit(1)

    print(f"[Setup] Running: {cmd}")
    try:
        subprocess.check_call(cmd, shell=True)
        print("[Setup] FFmpeg installed successfully.")
    except subprocess.CalledProcessError:
        print("[Error] Failed to install FFmpeg. Please install it manually.")
        sys.exit(1)

def check_python_libs():
    libs = ["InquirerPy", "rich"]
    missing = []
    for lib in libs:
        if importlib.util.find_spec(lib) is None:
            missing.append(lib)
    
    if missing:
        print(f"[Setup] Missing python libraries: {', '.join(missing)}. Installing...")
        cmd = [sys.executable, "-m", "pip", "install"] + missing
        try:
            subprocess.check_call(cmd)
            print("[Setup] Python libraries installed.")
        except subprocess.CalledProcessError:
            print("[Error] Failed to install python libraries.")
            sys.exit(1)
    else:
        print("[Setup] Python libraries found.")

def check_deps():
    print("[Setup] Checking dependencies...")
    if not check_command("ffmpeg"):
        install_ffmpeg()
    else:
        print("[Setup] FFmpeg found.")
    
    check_python_libs()

if __name__ == "__main__":
    check_deps()
