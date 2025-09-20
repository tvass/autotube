"""YouTube video downloader using yt-dlp."""

import os
import yt_dlp
from typing import Dict, Optional, List
from pathlib import Path
import glob


def get_video_filename(
    url: str, output_dir: str = "downloads", format: str = "mp4"
) -> Optional[str]:
    """Get the expected filename for a video without downloading it.

    Args:
        url: Video URL
        output_dir: Directory where the video would be saved
        format: Expected video format

    Returns:
        Expected filename path or None on error
    """
    ydl_opts = {
        "outtmpl": os.path.join(output_dir, "%(title)s.%(ext)s"),
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            filename = ydl.prepare_filename(info)

            # If the filename doesn't have the desired extension, add it
            if not filename.endswith(f".{format}"):
                base_name = os.path.splitext(filename)[0]
                filename = f"{base_name}.{format}"

            return filename
    except Exception as e:
        print(f"Error getting video filename: {e}")
        return None


def video_exists(url: str, output_dir: str = "downloads", format: str = "mp4") -> bool:
    """Check if a video file already exists in the output directory.

    Args:
        url: Video URL
        output_dir: Directory to check for the video
        format: Video format to check for

    Returns:
        True if video exists, False otherwise
    """
    expected_filename = get_video_filename(url, output_dir, format)

    if expected_filename and os.path.exists(expected_filename):
        return True

    # Also check for similar filenames (yt-dlp might add suffixes)
    if expected_filename:
        base_name = os.path.splitext(os.path.basename(expected_filename))[0]
        pattern = os.path.join(output_dir, f"{base_name}*.{format}")
        matching_files = glob.glob(pattern)
        return len(matching_files) > 0

    return False


def download_video(
    url: str,
    output_dir: str = "downloads",
    quality: str = "best",
    format: str = "mp4",
    additional_options: Optional[Dict] = None,
    skip_existing: bool = True,
) -> Dict:
    """Download a video using yt-dlp.

    Args:
        url: Video URL to download
        output_dir: Directory to save the downloaded video
        quality: Video quality (best, worst, or specific format)
        format: Preferred video format
        additional_options: Additional yt-dlp options
        skip_existing: Skip download if file already exists

    Returns:
        Dictionary with download information
    """
    # Check if video already exists
    if skip_existing and video_exists(url, output_dir, format):
        filename = get_video_filename(url, output_dir, format)
        print(f"Video already exists: {filename}")

        # Get video info without downloading
        info = get_video_info(url)
        if info:
            return {
                "success": True,
                "title": info["title"],
                "duration": info["duration"],
                "uploader": info["uploader"],
                "view_count": info["view_count"],
                "filename": filename,
                "url": url,
                "skipped": True,
                "message": "Video already exists",
            }
        else:
            return {
                "success": True,
                "filename": filename,
                "url": url,
                "skipped": True,
                "message": "Video already exists",
            }

    # Create output directory if it doesn't exist
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    # Set up yt-dlp options
    ydl_opts = {
        "outtmpl": os.path.join(output_dir, "%(title)s.%(ext)s"),
        "format": f"{quality}[ext={format}]/best[ext={format}]/best",
        "quiet": False,
        "no_warnings": False,
        "extract_flat": False,
    }

    # Merge additional options if provided
    if additional_options:
        ydl_opts.update(additional_options)

    # Download the video
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)

            # Return download information
            return {
                "success": True,
                "title": info.get("title", "Unknown"),
                "duration": info.get("duration", 0),
                "uploader": info.get("uploader", "Unknown"),
                "view_count": info.get("view_count", 0),
                "filename": ydl.prepare_filename(info),
                "url": url,
            }
    except Exception as e:
        return {"success": False, "error": str(e), "url": url}


def download_multiple_videos(
    urls: List[str],
    output_dir: str = "downloads",
    quality: str = "best",
    format: str = "mp4",
    skip_existing: bool = True,
) -> List[Dict]:
    """Download multiple videos.

    Args:
        urls: List of video URLs to download
        output_dir: Directory to save the downloaded videos
        quality: Video quality
        format: Preferred video format
        skip_existing: Skip download if files already exist

    Returns:
        List of download results
    """
    results = []

    for i, url in enumerate(urls, 1):
        print(f"\nProcessing video {i}/{len(urls)}: {url}")
        result = download_video(
            url, output_dir, quality, format, skip_existing=skip_existing
        )
        results.append(result)

        if result["success"]:
            if result.get("skipped"):
                print(f"⊖ Skipped (already exists): {result.get('title', 'Unknown')}")
            else:
                print(f"✓ Successfully downloaded: {result['title']}")
        else:
            print(f"✗ Failed to download: {result['error']}")

    return results


def get_video_info(url: str) -> Optional[Dict]:
    """Get video information without downloading.

    Args:
        url: Video URL

    Returns:
        Video information dictionary or None on error
    """
    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "extract_flat": False,
        "skip_download": True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)

            return {
                "title": info.get("title", "Unknown"),
                "duration": info.get("duration", 0),
                "uploader": info.get("uploader", "Unknown"),
                "upload_date": info.get("upload_date", ""),
                "view_count": info.get("view_count", 0),
                "like_count": info.get("like_count", 0),
                "description": info.get("description", ""),
                "thumbnail": info.get("thumbnail", ""),
                "url": url,
            }
    except Exception as e:
        print(f"Error getting video info: {e}")
        return None


def download_audio_only(
    url: str,
    output_dir: str = "downloads/audio",
    audio_format: str = "mp3",
    audio_quality: str = "192",
) -> Dict:
    """Download only audio from a video.

    Args:
        url: Video URL
        output_dir: Directory to save the audio file
        audio_format: Audio format (mp3, m4a, etc.)
        audio_quality: Audio bitrate in kbps

    Returns:
        Download result dictionary
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": os.path.join(output_dir, "%(title)s.%(ext)s"),
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": audio_format,
                "preferredquality": audio_quality,
            }
        ],
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)

            return {
                "success": True,
                "title": info.get("title", "Unknown"),
                "duration": info.get("duration", 0),
                "uploader": info.get("uploader", "Unknown"),
                "format": audio_format,
                "url": url,
            }
    except Exception as e:
        return {"success": False, "error": str(e), "url": url}
