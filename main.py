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

# Deferred imports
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
TimeElapsedColumn = None
TimeRemainingColumn = None
rprint = None
console = None
Align = None
Columns = None

def load_ui_libs():
    global inquirer, Choice, Separator, Console, Panel, Table, Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn, TimeElapsedColumn, TimeRemainingColumn, rprint, console, Align, Columns
    from InquirerPy import inquirer
    from InquirerPy.base.control import Choice
    from InquirerPy.separator import Separator
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn, TimeElapsedColumn, TimeRemainingColumn
    from rich.align import Align
    from rich.columns import Columns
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
            current_dir = start_dir 
            continue

        dirs = []
        files = []
        
        dirs.append(Choice(value="..", name=".. (Parent Directory)"))

        for item in items:
            full_path = os.path.join(current_dir, item)
            if os.path.isdir(full_path):
                dirs.append(Choice(value=item, name=f"{item}/"))
            else:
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
    if not scan_data:
        return [], [], [], {}

    video = []
    audio = []
    subs = []
    
    # Existing Config Summary
    summary = {
        "video": "N/A",
        "audio": [],
        "subs": [],
        "container": scan_data.get("format", {}).get("format_name", "unknown")
    }
    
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
            res = f"{width}x{height}"
            video.append(f"{codec.upper()} ({res})")
            summary["video"] = f"{codec.upper()} ({res})"
        elif type_ == "audio":
            channels = stream.get("channels", "?")
            label += f" [{channels}ch]"
            audio.append({"name": label, "value": idx})
            summary["audio"].append(f"{lang.upper()} {codec.upper()} {channels}ch")
        elif type_ == "subtitle":
            subs.append({"name": label, "value": idx, "codec": codec})
            summary["subs"].append(f"{lang.upper()} ({codec})")

    return video, audio, subs, summary

def configure_video(config):
    choice = inquirer.select(
        message="Convert Video Codec?",
        choices=[
            Choice(value="copy", name="No Change (Copy Stream)"),
            Choice(value="yes", name="Yes (Re-encode)")
        ]
    ).execute()

    if choice == "yes":
        codec = inquirer.select(
            message="Target Codec & Quality:",
            choices=[
                Choice(value="h264_standard", name="H.264 (Standard Quality)"),
                Choice(value="h264_small", name="H.264 (Compressed / Smaller File)"),
                Choice(value="h265_standard", name="H.265 (HEVC / Standard Quality)"),
                Choice(value="h265_small", name="H.265 (HEVC / Compressed / Tiny File)")
            ]
        ).execute()
        config["video_mode"] = codec
    else:
        config["video_mode"] = "copy"

def configure_audio(config, audio_tracks):
    if not audio_tracks:
        rprint("[yellow]No audio tracks found.[/yellow]")
        return

    # 1. Track Selection
    action = inquirer.select(
        message="Audio Selection:",
        choices=[
            Choice(value="keep_all", name="No Change (Keep All Tracks)"),
            Choice(value="select", name="Select Tracks to Keep")
        ]
    ).execute()
    
    if action == "select":
        keep_indexes = inquirer.checkbox(
            message="Select Audio Tracks to KEEP (Space to toggle):",
            choices=audio_tracks,
            validate=lambda result: len(result) >= 1,
            invalid_message="Select at least one track."
        ).execute()
        config["audio_keep_indexes"] = keep_indexes
    else:
        config["audio_keep_indexes"] = None # Keep all

    # 2. Codec Selection
    codec = inquirer.select(
        message="Audio Codec:",
        choices=[
            Choice(value="copy", name="No Change (Copy)"),
            Choice(value="aac", name="AAC (Universal Audio)"),
            Choice(value="libmp3lame", name="MP3 (MPEG Audio)"),
            Choice(value="ac3", name="AC3 (Dolby Digital)"),
        ]
    ).execute()
    config["audio_codec"] = codec
    if codec == "libmp3lame":
        config["audio_codec_display"] = "MP3" # For nice display
    else:
        config["audio_codec_display"] = codec.upper()

def configure_subtitles(config, sub_tracks):
    action = inquirer.select(
        message="Subtitle Action:",
        choices=[
            Choice(value="keep", name="No Change (Keep Existing)"),
            Choice(value="attach", name="Attach External File (.srt/.ass)"),
            Choice(value="extract", name="Extract Subtitle to File"),
            Choice(value="remove_specific", name="Remove Specific Subtitles"),
            Choice(value="remove_all", name="Remove ALL Subtitles")
        ]
    ).execute()
    config["subtitle_action"] = action

    if action == "attach":
        sub_path = inquirer.filepath(
            message="Select Subtitle File:",
            default=os.getcwd(),
            validate=lambda result: os.path.isfile(result) and result.lower().endswith(('.srt', '.ass', '.ssa')),
            only_files=True
        ).execute()
        config["subtitle_attach_file"] = sub_path
        
    elif action == "extract":
        if not sub_tracks:
            rprint("[yellow]No subtitles to extract![/yellow]")
            config["subtitle_action"] = "keep" # Revert
            time.sleep(1)
            return
        
        extract_idx = inquirer.select(
            message="Select Track to Extract:",
            choices=sub_tracks
        ).execute()
        config["subtitle_extract_index"] = extract_idx
        
        for s in sub_tracks:
            if s["value"] == extract_idx:
                config["subtitle_extract_codec"] = s["codec"]
                break
                
    elif action == "remove_specific":
        if not sub_tracks:
            rprint("[yellow]No subtitles to remove![/yellow]")
            config["subtitle_action"] = "keep"
            time.sleep(1)
        else:
            remove_subs = inquirer.checkbox(
                message="Select Tracks to REMOVE:",
                choices=sub_tracks
            ).execute()
            config["subtitle_remove_indexes"] = remove_subs

def configure_container(config, input_file):
    choice = inquirer.select(
        message="Output Container:",
        choices=[
            Choice(value="original", name="No Change (Keep Original Container)"),
            Choice(value="mkv", name="MKV (Matroska)"),
            Choice(value="mp4", name="MP4 (Universal)")
        ]
    ).execute()
    
    if choice == "original":
        ext = os.path.splitext(input_file)[1].replace(".", "").lower()
        config["container"] = ext
        config["container_display"] = "Original"
    else:
        config["container"] = choice
        config["container_display"] = choice.upper()

def run_job(config, scan_data):
    job_builder = builder.JobBuilder(config)
    jobs = job_builder.build()
    
    rprint("\n[bold cyan]Starting Jobs...[/bold cyan]")
    
    total_start_time = time.time()
    successful_outputs = []
    errors = []

    for i, job in enumerate(jobs):
        cmd = job["cmd"]
        output_path = job["output"]
        desc = job.get("desc", "Processing")
        
        duration = float(scan_data.get("format", {}).get("duration", 0))
        
        rprint(f"\n[bold blue]Job {i+1}/{len(jobs)}: {desc}[/bold blue]")
        
        columns = [
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            TimeElapsedColumn(),
        ]
        
        # Add ETA for media processing only (Requirement 1)
        if "Media" in desc:
            columns.append("| ETA:")
            columns.append(TimeRemainingColumn())
            
        return_code = None
        
        with Progress(*columns, console=console) as progress:
            task = progress.add_task(desc, total=duration if duration > 0 else None)
            
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                bufsize=1
            )
            
            time_pattern = re.compile(r"time=(\d{2}):(\d{2}):(\d{2})\.(\d{2})")

            for line in process.stdout:
                match = time_pattern.search(line)
                if match and duration > 0:
                    h, m, s, cs = map(int, match.groups())
                    current_seconds = h*3600 + m*60 + s + cs/100
                    progress.update(task, completed=current_seconds)
                
            process.wait()
            return_code = process.returncode
            
            if return_code == 0:
                progress.update(task, completed=duration)
        
        # Immediate Output Notification (Requirement 2)
        if return_code == 0:

            # --- SUBTITLE SANITIZER ---
            if output_path.endswith(".srt"):
                try:
                    builder.sanitize_srt_file(output_path)
                    rprint(f"[dim]  ↳ Sanitized SRT for better compatibility[/dim]")
                except Exception as e:
                    rprint(f"[red]  ↳ Warning: Failed to sanitize SRT ({e})[/red]")
            # --- END SANITIZER ---

            successful_outputs.append(output_path)
            rprint(f"[bold green]✓ Job {i+1} Finished![/bold green]")
            rprint(f"File saved to: [yellow]{output_path}[/yellow]")
        else:
            errors.append(f"Job {i+1} failed: {output_path}")
            break

    # Final Summary
    end_time = time.time()
    total_time = end_time - total_start_time
    formatted_time = format_duration(total_time)
    
    print() # Spacer
    if not errors:
        rprint(f"[bold green]All processing completed successfully![/bold green]")
        rprint(f"Total Session Time: [cyan]{formatted_time}[/cyan]")
        
        rprint("\n[bold white]Press ANY KEY to continue...[/bold white]")
        inquirer.text(message="").execute()
        return True
    else:
        rprint(f"[bold red]Errors occurred during the process:[/bold red]")
        for e in errors:
            rprint(f" - {e}")
        rprint("\n[bold white]Press ANY KEY to return to dashboard...[/bold white]")
        inquirer.text(message="").execute()
        return False

def display_header(hardware_info):
    title = """
    ███████ ███████ ██    ██ ██     ██  ██████  ██████ █████ 
    ██      ██      ██    ██        ██ ██    ██ ██  ██ ██     
    █████   █████    ██  ██  ██ ██████ ██    ██ ██████ █████ 
    ██      ██        ████   ██ ██  ██ ██    ██ ██        ██
    ██      ██         ██    ██ ██████  ██████  ██     █████ 
    """
    
    content = f"[bold cyan]{title}[/bold cyan]\n"
    content += f"[bold yellow]                  Version 0.8   |   By HRIDOY-BUZZ[/bold yellow]\n\n"
    content += f"      [bold white]Hardware Detected:[/bold white] [bold green]{hardware_info.upper()}[/bold green]"
    
    rprint(Panel(Align.center(content), border_style="cyan"))

def main():
    clear_screen()
    dependencies.check_deps()
    load_ui_libs()
    hw = hardware.detect_hardware()
    
    while True: # Outer loop for File Selection
        clear_screen()
        
        # Enhanced Home Page Decoration
        display_header(hw)

        input_file = get_file_selection(os.getcwd())
        
        scan_data = scanner.scan_file(input_file)
        if not scan_data:
            rprint("[red]Failed to scan file. Press Enter to try again.[/red]")
            input()
            continue
            
        video_info, audio_tracks, sub_tracks, source_summary = parse_streams(scan_data)
        
        # Initialize Default Config
        input_dir = os.path.dirname(input_file)
        output_dir = os.path.join(input_dir, "FFVidOps_Converted")
        original_ext = os.path.splitext(input_file)[1].replace(".", "").lower()

        config = {
            "input_file": input_file,
            "hardware": hw,
            "output_dir": output_dir,
            "video_mode": "copy",
            "audio_keep_indexes": None, # Keep All
            "audio_codec": "copy",
            "audio_codec_display": "COPY",
            "subtitle_action": "keep",
            "container": original_ext,
            "container_display": "Original"
        }

        # Configuration Loop (The Dashboard)
        while True:
            clear_screen()
            
            # Show Header on Dashboard too
            display_header(hw)
            
            # Summary Panel Construction
            
            # --- Source Column ---
            src_audio_txt = "\n".join([f"- {a}" for a in source_summary["audio"]]) if source_summary["audio"] else "None"
            src_sub_txt = "\n".join([f"- {s}" for s in source_summary["subs"]]) if source_summary["subs"] else "None"
            
            source_text = f"[bold underline]SOURCE FILE DETAILS[/bold underline]\n\n"
            source_text += f"[bold]Container:[/bold] {source_summary['container']}\n"
            source_text += f"[bold]Video:[/bold]     {source_summary['video']}\n"
            source_text += f"[bold]Audio:[/bold]\n{src_audio_txt}\n"
            source_text += f"[bold]Subtitles:[/bold]\n{src_sub_txt}"

            # --- Target Column ---
            # Format Audio Description
            a_desc = "No Change (Keep All)"
            if config["audio_keep_indexes"]:
                a_desc = f"Keep {len(config['audio_keep_indexes'])} Trks"
            a_desc += f"\nCodec: {config.get('audio_codec_display', 'COPY')}"

            # Format Subtitle Description
            s_desc = config["subtitle_action"]
            if s_desc == "keep": s_desc = "No Change"
            
            # Format Video Description
            v_desc = config["video_mode"]
            if v_desc == "copy": v_desc = "No Change"
            else: v_desc = v_desc.replace("_", " ").title()

            target_text = f"[bold underline]TARGET CONFIGURATION[/bold underline]\n\n"
            target_text += f"[bold]Container:[/bold] {config.get('container_display')}\n"
            target_text += f"[bold]Video:[/bold]     {v_desc}\n"
            target_text += f"[bold]Audio:[/bold]     {a_desc}\n"
            target_text += f"[bold]Subtitles:[/bold] {s_desc}"

            # Combine Columns
            # We use a Table to align them perfectly side-by-side
            layout_table = Table(show_header=False, box=None, padding=(0, 2), expand=True)
            layout_table.add_column("Source", ratio=1)
            layout_table.add_column("Target", ratio=1)
            layout_table.add_row(source_text, target_text)

            rprint(Panel(
                layout_table,
                title=f"JOB DASHBOARD: {os.path.basename(input_file)}",
                subtitle=f"Output: {output_dir}",
                border_style="green"
            ))

            menu_action = inquirer.select(
                message="Select an option:",
                choices=[
                    Choice(value="video", name="1. Edit Video Settings"),
                    Choice(value="audio", name="2. Edit Audio Settings"),
                    Choice(value="subs", name="3. Edit Subtitle Settings"),
                    Choice(value="cont", name="4. Edit Output Container"),
                    Separator(),
                    Choice(value="run", name="▶  PROCESS JOB"),
                    Choice(value="file", name="←  Back to File Selection"),
                    Choice(value="exit", name="X  Exit App")
                ]
            ).execute()

            if menu_action == "video":
                configure_video(config)
            elif menu_action == "audio":
                configure_audio(config, audio_tracks)
            elif menu_action == "subs":
                configure_subtitles(config, sub_tracks)
            elif menu_action == "cont":
                configure_container(config, input_file)
            elif menu_action == "run":
                should_go_home = run_job(config, scan_data)
                if should_go_home:
                    break # Break inner loop, go to outer loop (Home)
            elif menu_action == "file":
                break # Break inner loop, go to outer loop
            elif menu_action == "exit":
                sys.exit(0)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nAborted by user.")
        sys.exit(0)
