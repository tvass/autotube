#!/usr/bin/env python3
"""
Autotube
From YT RSS to yt-dlp
"""
import sys
import time
import argparse
import feedparser
from datetime import datetime
from src.config import load_config, CONFIG
from src.downloader import download_video, video_exists


def parse_feed(feed_url):
    """Parse RSS feed and return entries."""
    try:
        feed = feedparser.parse(feed_url)
        if feed.bozo:
            print(f"Warning: Feed parsing had issues: {feed.bozo_exception}")
        return feed.entries
    except Exception as e:
        print(f"Error parsing feed: {e}")
        return []


def display_entries(
    entries, max_entries=10, auto_download=False, output_directory="downloads"
):
    """Display RSS feed entries and optionally download videos.

    Args:
        entries: RSS feed entries
        max_entries: Maximum number of entries to display
        auto_download: Whether to automatically download videos
        output_directory: Directory to save downloaded videos
    """
    if not entries:
        print("No entries found")
        return

    print(
        f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Found {len(entries)} entries:"
    )
    print("-" * 80)

    for i, entry in enumerate(entries[:max_entries], 1):
        title = entry.get("title", "No title")
        author = entry.get("author", "Unknown")
        published = entry.get("published", "Unknown date")
        link = entry.get("link", "")

        print(f"{i}. {title}")
        print(f"   Author: {author}")
        print(f"   Published: {published}")
        print(f"   Link: {link}")

        # Check if video exists and download if needed
        if auto_download and link:
            if video_exists(link, output_directory):
                print(f"   Status: Already downloaded")
            else:
                print(f"   Status: Downloading...")
                result = download_video(link, output_directory)
                if result["success"]:
                    print(f"   Status: Downloaded successfully")
                else:
                    print(
                        f"   Status: Download failed - {result.get('error', 'Unknown error')}"
                    )

        print()


def main():
    """Main entry point for RSS feed monitor."""
    # Load configuration
    load_config()

    # Get feed URL from config
    feed_url = CONFIG.get("RSS_FEED_URL")
    interval = CONFIG.get("INTERVAL")
    max_videos = CONFIG.get("MAX_VIDEOS")
    auto_download = CONFIG.get("AUTO_DOWNLOAD")
    output_directory = CONFIG.get("OUTPUT_DIRECTORY")

    if not feed_url:
        print(
            "Error: No RSS feed URL configured. Please set RSS_FEED_URL in config.yaml or environment variable."
        )
        sys.exit(1)

    print("RSS Feed Monitor")
    print("=" * 80)
    print(f"Monitoring: {feed_url}")
    print(f"Refresh interval: {interval} seconds")
    print(f"Max videos: {max_videos}")
    print(f"Auto-download: {'Yes' if auto_download else 'No'}")
    if auto_download:
        print(f"Output directory: {output_directory}")
    print("\nPress Ctrl+C to stop monitoring")
    print("=" * 80)

    try:
        while True:
            entries = parse_feed(feed_url)
            display_entries(entries, max_videos, auto_download, output_directory)

            print(f"\nNext update in {interval} seconds...")
            time.sleep(interval)

            # Clear screen for next update (optional)
            print("\n" * 2)

    except KeyboardInterrupt:
        print("\n\nMonitoring stopped.")
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
