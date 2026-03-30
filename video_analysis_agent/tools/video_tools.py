"""Video ingestion tools — download from URL (yt-dlp) and validate local files (ffprobe)."""

import json
import os
import subprocess
from pathlib import Path

TMP_DIR = Path(__file__).parent.parent.parent / "tmp_videos"
MAX_DURATION = 180  # seconds
SUPPORTED_FORMATS = {"mp4", "mov", "webm", "mkv"}


def download_video(url: str) -> dict:
    """Downloads a video from a TikTok, Instagram, or YouTube URL using yt-dlp.

    Args:
        url: The social media video URL to download.

    Returns:
        dict with status, file_path, duration_seconds, format, and title.
    """
    TMP_DIR.mkdir(parents=True, exist_ok=True)

    # Step 1: Get video info without downloading
    info_cmd = ["yt-dlp", "--dump-json", "--no-download", url]
    try:
        result = subprocess.run(
            info_cmd, capture_output=True, text=True, timeout=60
        )
    except FileNotFoundError:
        return {"status": "error", "message": "yt-dlp is not installed. Install with: pip install yt-dlp"}
    except subprocess.TimeoutExpired:
        return {"status": "error", "message": "Timed out fetching video info."}

    if result.returncode != 0:
        return {"status": "error", "message": f"Failed to get video info: {result.stderr[:500]}"}

    try:
        info = json.loads(result.stdout)
    except json.JSONDecodeError:
        return {"status": "error", "message": "Could not parse video metadata from yt-dlp."}

    duration = info.get("duration", 0)
    if duration > MAX_DURATION:
        return {
            "status": "error",
            "message": f"Video is {duration}s, exceeds maximum of {MAX_DURATION}s.",
        }

    # Step 2: Download
    output_template = str(TMP_DIR / "%(id)s.%(ext)s")
    download_cmd = [
        "yt-dlp",
        "-f", "best[ext=mp4]/best",
        "-o", output_template,
        "--no-playlist",
        "--print-json",
        url,
    ]
    try:
        dl_result = subprocess.run(
            download_cmd, capture_output=True, text=True, timeout=300
        )
    except subprocess.TimeoutExpired:
        return {"status": "error", "message": "Video download timed out (5 min limit)."}

    if dl_result.returncode != 0:
        return {"status": "error", "message": f"Download failed: {dl_result.stderr[:500]}"}

    try:
        dl_info = json.loads(dl_result.stdout)
    except json.JSONDecodeError:
        return {"status": "error", "message": "Could not parse download result."}

    video_id = dl_info.get("id", "unknown")
    ext = dl_info.get("ext", "mp4")
    file_path = TMP_DIR / f"{video_id}.{ext}"

    # Fallback: search for the file with different extensions
    if not file_path.exists():
        for try_ext in ["mp4", "webm", "mkv", "mov"]:
            candidate = TMP_DIR / f"{video_id}.{try_ext}"
            if candidate.exists():
                file_path = candidate
                ext = try_ext
                break

    if not file_path.exists():
        return {"status": "error", "message": "Downloaded file not found on disk."}

    return {
        "status": "success",
        "file_path": str(file_path.resolve()),
        "duration_seconds": dl_info.get("duration", duration),
        "format": ext,
        "title": dl_info.get("title", "Unknown"),
    }


def validate_video(file_path: str) -> dict:
    """Validates a local video file for analysis.

    Args:
        file_path: Absolute or relative path to the video file.

    Returns:
        dict with status, file_path, duration_seconds, and format.
    """
    path = Path(file_path).resolve()

    if not path.exists():
        return {"status": "error", "message": f"File not found: {file_path}"}

    ext = path.suffix.lstrip(".").lower()
    if ext not in SUPPORTED_FORMATS:
        return {
            "status": "error",
            "message": f"Unsupported format '.{ext}'. Supported: {', '.join(SUPPORTED_FORMATS)}",
        }

    # Use ffprobe to get duration
    probe_cmd = [
        "ffprobe",
        "-v", "quiet",
        "-print_format", "json",
        "-show_format",
        str(path),
    ]
    try:
        result = subprocess.run(probe_cmd, capture_output=True, text=True, timeout=30)
    except FileNotFoundError:
        return {"status": "error", "message": "ffprobe (ffmpeg) is not installed. Install ffmpeg and ensure it's on PATH."}
    except subprocess.TimeoutExpired:
        return {"status": "error", "message": "ffprobe timed out reading video metadata."}

    if result.returncode != 0:
        return {"status": "error", "message": f"ffprobe failed: {result.stderr[:500]}"}

    try:
        probe_data = json.loads(result.stdout)
        duration = float(probe_data.get("format", {}).get("duration", 0))
    except (json.JSONDecodeError, ValueError):
        return {"status": "error", "message": "Could not parse video duration from ffprobe."}

    if duration > MAX_DURATION:
        return {
            "status": "error",
            "message": f"Video is {duration:.0f}s, exceeds maximum of {MAX_DURATION}s.",
        }

    return {
        "status": "success",
        "file_path": str(path),
        "duration_seconds": round(duration),
        "format": ext,
    }
