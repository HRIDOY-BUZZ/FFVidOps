import shutil
import subprocess
import sys
import platform
import os
import importlib.util

# --- PATH CONFIGURATION (THE FIX) ---
# Determine the directory where this script file is located
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
# Anchor the .venv to this project directory
VENV_DIR = os.path.join(PROJECT_ROOT, ".venv")
# ------------------------------------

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

def print_sudo_warning(pkg_name):
    """Prints a bold colorful warning about one-time installation."""
    print(f"\n\033[1;93m[ATTENTION] Missing dependency: {pkg_name}\033[0m")
    print(f"\033[1;93mThis is a ONE-TIME setup operation.\033[0m")
    print(f"\033[93mThe app needs to install system packages. You may be asked for your 'sudo' password.\033[0m")
    print(f"\033[93mAfter this, you won't need to do this again.\033[0m\n")

def install_ffmpeg():
    print_sudo_warning("FFmpeg")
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

def install_venv_package():
    print_sudo_warning("python3-venv")
    print("[Setup] The 'venv' module appears to be incomplete. Attempting to install 'python3-venv'...")
    distro = get_distro()
    
    # Python version specific package for Debian/Ubuntu (e.g., python3.12-venv)
    py_ver = f"python{sys.version_info.major}.{sys.version_info.minor}-venv"
    
    commands = {
        "ubuntu": f"sudo apt-get update && sudo apt-get install -y {py_ver}",
        "debian": f"sudo apt-get update && sudo apt-get install -y {py_ver}",
        "arch": "sudo pacman -S --noconfirm python",
        "fedora": "sudo dnf install -y python3-venv",
        "opensuse": "sudo zypper install -y python3-base",
    }
    
    cmd = commands.get(distro)
    if not cmd:
         if os.path.exists("/etc/debian_version"):
             cmd = f"sudo apt-get update && sudo apt-get install -y {py_ver}"
         else:
             print(f"[Error] Could not determine package manager for distro: {distro}. Please install {py_ver} manually.")
             sys.exit(1)
             
    print(f"[Setup] Running: {cmd}")
    try:
        subprocess.check_call(cmd, shell=True)
        print("[Setup] Venv package installed successfully.")
    except subprocess.CalledProcessError:
        print("[Error] Failed to install venv package. Please install it manually.")
        sys.exit(1)

def are_libs_installed(libs):
    for lib in libs:
        if importlib.util.find_spec(lib) is None:
            return False
    return True

def ensure_venv_and_libs():
    libs = ["InquirerPy", "rich"]
    
    # 1. Check if libs are already available (system or current venv)
    if are_libs_installed(libs):
        print("[Setup] Python libraries found.")
        return

    # 2. If missing, check if we are in a venv
    in_venv = sys.prefix != sys.base_prefix
    
    if in_venv:
        print(f"[Setup] Missing libraries: {', '.join(libs)}. Installing in current venv...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install"] + libs)
            print("[Setup] Python libraries installed.")
        except subprocess.CalledProcessError:
            print("[Error] Failed to install libraries in venv.")
            sys.exit(1)
        return

    # 3. If missing and NOT in venv, we must bootstrap a local venv to avoid PEP 668 errors
    print("[Setup] System is externally managed. Bootstrapping local virtual environment...")
    
    # USE THE FIXED PATH (Defined at top of file)
    venv_dir = VENV_DIR
    venv_python = os.path.join(venv_dir, "bin", "python")
    
    # Check if existing venv is valid (has pip)
    if os.path.exists(venv_python):
        try:
            subprocess.check_call([venv_python, "-m", "pip", "--version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except subprocess.CalledProcessError:
            print("[Setup] Detected broken .venv (missing pip). Removing...")
            shutil.rmtree(venv_dir)

    # Create venv if it doesn't exist
    if not os.path.exists(venv_python):
        print(f"[Setup] Creating .venv at {venv_dir}...")
        try:
            subprocess.check_call([sys.executable, "-m", "venv", venv_dir])
        except subprocess.CalledProcessError:
             print("[Warning] Failed to create venv. Attempting to fix missing python3-venv package...")
             
             # Clean up partial venv if it exists
             if os.path.exists(venv_dir):
                 shutil.rmtree(venv_dir)
                 
             install_venv_package()
             
             # Retry creation
             try:
                subprocess.check_call([sys.executable, "-m", "venv", venv_dir])
                print("[Setup] .venv created successfully on retry.")
             except subprocess.CalledProcessError:
                print("[Error] Still unable to create virtual environment. Please install python3-venv manually.")
                sys.exit(1)

    # Install deps in venv
    print("[Setup] Installing dependencies into .venv...")
    try:
        subprocess.check_call([venv_python, "-m", "pip", "install"] + libs)
    except subprocess.CalledProcessError:
        print("[Error] Failed to install dependencies into .venv.")
        sys.exit(1)

    # Restart script using the venv python
    print("[Setup] Restarting application inside virtual environment...")
    
    args = [venv_python] + sys.argv
    os.execv(venv_python, args)

def check_deps():
    print("[Setup] Checking dependencies...")
    if not check_command("ffmpeg"):
        install_ffmpeg()
    else:
        print("[Setup] FFmpeg found.")
    
    ensure_venv_and_libs()

if __name__ == "__main__":
    check_deps()