import os
import sys
import subprocess
import time
import re

# Local modules
import dependencies
import hardware
import scanner
import builder

# Deferred imports (will be imported after dependency check)
inquirer = None
Choice = None
Separator = None
Console = None
Panel = None
Table = None
Progress = None
SpinnerColumn = None
TextColumn = None
BarColumn = None
TaskProgressColumn = None
rprint = None
console = None

def load_ui_libs():
    global inquirer, Choice, Separator, Console, Panel, Table, Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn, rprint, console
    from InquirerPy import inquirer
    from InquirerPy.base.control import Choice
    from InquirerPy.separator import Separator
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
    from rich import print as rprint
    console = Console()

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def format_duration(seconds):
    return time.strftime('%H:%M:%S', time.gmtime(seconds))

def get_file_selection(start_dir):
    current_dir = start_dir
    while True:
        try:
            items = os.listdir(current_dir)
            items.sort()
        except PermissionError:
            rprint("[red]Permission denied![/red]")
            current_dir = start_dir # fallback
            continue

        dirs = []
        files = []
        
        # Add parent directory option
        dirs.append(Choice(value="..", name=".. (Parent Directory)"))

        for item in items:
            full_path = os.path.join(current_dir, item)
            if os.path.isdir(full_path):
                dirs.append(Choice(value=item, name=f"{item}/"))
            else:
                # Filter video files
                if item.lower().endswith(('.mkv', '.mp4', '.avi', '.mov', '.flv', '.webm', '.m4v')):
                    files.append(Choice(value=item, name=item))

        choices = dirs + [Separator()] + files
        
        selection = inquirer.select(
            message=f"Select a video file (Current: {current_dir}):",
            choices=choices,
            default=None
        ).execute()

        if selection == "..":
            current_dir = os.path.dirname(current_dir)
        elif os.path.isdir(os.path.join(current_dir, selection)):
            current_dir = os.path.join(current_dir, selection)
        else:
            return os.path.join(current_dir, selection)

def parse_streams(scan_data):
    """
    Parses scan data into lists of formatted strings/objects for menus.
    """
    if not scan_data:
        return [], [], []

    video = []
    audio = []
    subs = []
    
    for stream in scan_data.get("streams", []):
        idx = stream.get("index")
        codec = stream.get("codec_name", "unknown")
        type_ = stream.get("codec_type")
        tags = stream.get("tags", {})
        lang = tags.get("language", "und")
        title = tags.get("title", "")
        
        label = f"Track {idx}: {lang.upper()} ({codec})"
        if title:
            label += f" - {title}"

        if type_ == "video":
            width = stream.get("width")
            height = stream.get("height")
            video.append(f"{codec.upper()} ({width}x{height})")
        elif type_ == "audio":
            channels = stream.get("channels", "?")
            label += f" [{channels}ch]"
            audio.append({"name": label, "value": idx})
        elif type_ == "subtitle":
            subs.append({"name": label, "value": idx, "codec": codec}) # Store codec for extraction

    return video, audio, subs

def main():
    clear_screen()
    
    # 1. Dependency Check
    dependencies.check_deps()
    
    # Load UI libraries after dependencies are ensured
    load_ui_libs()
    
    # 2. Hardware Detection
    hw = hardware.detect_hardware()
    
    # 3. Splash
    rprint(Panel.fit(
        f"[bold cyan]FFVIDOPS v0.1[/bold cyan]\n"
        f"Linux FFmpeg Automation Suite\n"
        f"Hardware Detected: [bold green]{hw.upper()}[/bold green]",
        title="[bold yellow]FFVidOps[/bold yellow]",
        subtitle="By [bold magenta]HRIDOY-BUZZ[/bold magenta]"
    ))

    # 4. File Selection
    input_file = get_file_selection(os.getcwd())
    
    # 5. Scan
    scan_data = scanner.scan_file(input_file)
    if not scan_data:
        sys.exit(1)
        
    video_info, audio_tracks, sub_tracks = parse_streams(scan_data)
    
    # Show Scan Results
    rprint(f"\n[bold]Scanning {os.path.basename(input_file)}...[/bold]")
    rprint(f"[green]Found Media Tracks:[/green]")
    for v in video_info:
        rprint(f"• Video: {v}")
    for a in audio_tracks:
        rprint(f"• Audio: {a['name']}")
    for s in sub_tracks:
        rprint(f"• Subtitle: {s['name']}")
    print()

    # 6. Configuration Menus
    # Output Directory: Same folder as input file + /converted
    input_dir = os.path.dirname(input_file)
    output_dir = os.path.join(input_dir, "converted")
    
    config = {
        "input_file": input_file,
        "hardware": hw,
        "output_dir": output_dir
    }

    # Step A: Video
    convert_choice = inquirer.select(
        message="Convert Video Codec?",
        choices=[
            Choice(value="copy", name="No Change (Copy Stream)"),
            Choice(value="yes", name="Yes (Re-encode)")
        ]
    ).execute()

    if convert_choice == "yes":
        codec_choice = inquirer.select(
            message="Target Codec:",
            choices=[
                Choice(value="convert_h264", name="H.264 (Standard Compatibility)"),
                Choice(value="convert_h265", name="H.265 (High Efficiency / Smaller File Size)")
            ]
        ).execute()
        config["video_mode"] = codec_choice
    else:
        config["video_mode"] = "copy"

    # Step B: Audio
    if audio_tracks:
        # Add "No Change" option as the first choice
        # If user selects this, we treat it as "keep all"
        
        # We need a way to distinguish "No Change" from specific selections.
        # Since this is a checkbox, typically we just list tracks.
        # Requirement: "For each menu, there should be a no change option (first one)"
        # Checkbox with "No Change" is tricky. If they check "No Change", should we ignore others?
        # Better approach: Make it a Select first: "Manage Audio?" -> No (Keep All) / Yes (Select Tracks)
        # Or follow the pattern:
        
        audio_action = inquirer.select(
             message="Audio Management:",
             choices=[
                 Choice(value="keep_all", name="No Change (Keep All Tracks)"),
                 Choice(value="select", name="Select Tracks to Keep")
             ]
        ).execute()
        
        if audio_action == "select":
            keep_audio = inquirer.checkbox(
                message="Select Audio Tracks to KEEP (Space to toggle):",
                choices=audio_tracks, # Value is index
                validate=lambda result: len(result) >= 1,
                invalid_message="Please select at least one audio track."
            ).execute()
            config["audio_keep_indexes"] = keep_audio
        else:
             config["audio_keep_indexes"] = None # None implies keep all
    else:
        config["audio_keep_indexes"] = None

    # Step C: Subtitles
    sub_action = inquirer.select(
        message="Subtitle Action:",
        choices=[
            Choice(value="keep", name="No Change (Keep Existing)"),
            Choice(value="attach", name="Attach External File (.srt/.ass)"),
            Choice(value="extract", name="Extract Subtitle to File"),
            Choice(value="remove_specific", name="Remove Specific Subtitles"),
            Choice(value="remove_all", name="Remove ALL Subtitles")
        ]
    ).execute()
    config["subtitle_action"] = sub_action

    if sub_action == "attach":
        # Simple file picker for subs (could be improved to start in current dir)
        sub_path = inquirer.filepath(
            message="Select Subtitle File:",
            default=os.getcwd(),
            validate=lambda result: os.path.isfile(result) and result.lower().endswith(('.srt', '.ass', '.ssa')),
            only_files=True
        ).execute()
        config["subtitle_attach_file"] = sub_path
        
    elif sub_action == "extract":
        if not sub_tracks:
            rprint("[yellow]No subtitles to extract![/yellow]")
            sys.exit(0)
        
        extract_idx = inquirer.select(
            message="Select Track to Extract:",
            choices=sub_tracks # Value is index
        ).execute()
        config["subtitle_extract_index"] = extract_idx
        
        # Find codec for extension logic
        for s in sub_tracks:
            if s["value"] == extract_idx:
                config["subtitle_extract_codec"] = s["codec"]
                break
                
    elif sub_action == "remove_specific":
        if not sub_tracks:
            rprint("[yellow]No subtitles to remove![/yellow]")
        else:
            remove_subs = inquirer.checkbox(
                message="Select Tracks to REMOVE:",
                choices=sub_tracks
            ).execute()
            config["subtitle_remove_indexes"] = remove_subs

    # Step D: Container (Only if not extracting)
    if sub_action != "extract":
        container_choices = [
            Choice(value="original", name="No Change (Keep Original Container)"),
            Choice(value="mkv", name="MKV (Matroska)"),
            Choice(value="mp4", name="MP4 (Universal)")
        ]
        
        container = inquirer.select(
            message="Output Container:",
            choices=container_choices
        ).execute()
        
        if container == "original":
             # Detect extension from input file
             ext = os.path.splitext(input_file)[1].replace(".", "").lower()
             config["container"] = ext
        else:
            config["container"] = container

    # 7. Build Command
    job = builder.JobBuilder(config)
    cmd, output_path = job.build()

    # 8. Summary
    
    # Helper to describe list
    audio_desc = "No Change (Keep All)"
    if config.get("audio_keep_indexes") is not None:
         audio_desc = f"Keep {len(config.get('audio_keep_indexes'))} tracks"

    video_desc = "No Change (Copy)"
    if config.get("video_mode") != "copy":
        video_desc = config.get("video_mode")

    sub_desc = sub_action
    if sub_action == "keep":
        sub_desc = "No Change (Keep Existing)"
        
    rprint(Panel(
        f"[bold]Input:[/bold] {input_file}\n"
        f"[bold]Output:[/bold] {output_path}\n\n"
        f"[bold]Actions:[/bold]\n"
        f"- Video: {video_desc}\n"
        f"- Audio: {audio_desc}\n"
        f"- Subtitles: {sub_desc}\n"
        f"- Container: {config.get('container', 'N/A')}",
        title="JOB SUMMARY",
        border_style="green"
    ))

    confirm = inquirer.confirm(message="Run this job now?").execute()
    if not confirm:
        rprint("[red]Aborted.[/red]")
        sys.exit(0)

    # 9. Execution
    rprint("\n[bold cyan]Processing...[/bold cyan]")
    
    # Progress Bar Attempt
    # We need total duration from scan data
    duration = float(scan_data.get("format", {}).get("duration", 0))
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        console=console
    ) as progress:
        task = progress.add_task("Rendering...", total=duration if duration > 0 else None)
        
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            universal_newlines=True,
            bufsize=1
        )
        
        # Regex to match time=HH:MM:SS.ms
        time_pattern = re.compile(r"time=(\d{2}):(\d{2}):(\d{2})\.(\d{2})")

        for line in process.stdout:
            # Check for time update
            match = time_pattern.search(line)
            if match and duration > 0:
                h, m, s, cs = map(int, match.groups())
                current_seconds = h*3600 + m*60 + s + cs/100
                progress.update(task, completed=current_seconds)
            
            # Optionally print last line of log to a footer or something? 
            # For now, just keep the progress bar clean.
            
        process.wait()
        
        if process.returncode == 0:
            progress.update(task, completed=duration)
            rprint(f"\n[bold green]Done! File saved to: {output_path}[/bold green]")
        else:
            rprint(f"\n[bold red]Error occurred! Return code: {process.returncode}[/bold red]")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nAborted by user.")
        sys.exit(0)
