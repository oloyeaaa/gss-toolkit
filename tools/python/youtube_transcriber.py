"""
YouTube Transcriber — Fetches transcript from any YouTube video URL.
Usage: python youtube_transcriber.py <youtube_url> [--output <path>]
"""

import sys
import re
import argparse
from youtube_transcript_api import YouTubeTranscriptApi


def extract_video_id(url: str) -> str:
    patterns = [
        r'(?:v=|/v/|youtu\.be/)([a-zA-Z0-9_-]{11})',
        r'^([a-zA-Z0-9_-]{11})$',
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    raise ValueError(f"Could not extract video ID from: {url}")


def format_timestamp(seconds: float) -> str:
    mins, secs = divmod(int(seconds), 60)
    hours, mins = divmod(mins, 60)
    if hours:
        return f"{hours}:{mins:02d}:{secs:02d}"
    return f"{mins}:{secs:02d}"


def fetch_transcript(video_id: str, with_timestamps: bool = True) -> str:
    api = YouTubeTranscriptApi()
    transcript = api.fetch(video_id)

    lines = []
    for snippet in transcript:
        text = snippet.text.strip()
        if with_timestamps:
            ts = format_timestamp(snippet.start)
            lines.append(f"[{ts}] {text}")
        else:
            lines.append(text)

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Fetch YouTube video transcript")
    parser.add_argument("url", help="YouTube video URL or video ID")
    parser.add_argument("-o", "--output", help="Save transcript to file")
    parser.add_argument("--no-timestamps", action="store_true", help="Omit timestamps")
    args = parser.parse_args()

    video_id = extract_video_id(args.url)
    print(f"Fetching transcript for video: {video_id}")

    transcript = fetch_transcript(video_id, with_timestamps=not args.no_timestamps)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(transcript)
        print(f"Saved to {args.output}")
    else:
        print("\n" + transcript)


if __name__ == "__main__":
    main()
