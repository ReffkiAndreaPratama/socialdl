"""socialdl — download video & photo from social media.

Platforms: Instagram, YouTube, X (Twitter), Facebook, TikTok.

Honest scope: this is a convenience wrapper around the open-source `yt-dlp`
(plus optional `gallery-dl` for images) and `ffmpeg`. It does NOT re-implement
platform extraction (which breaks constantly); it relies on a current `yt-dlp`.
Only download content you own, have permission for, or that is licensed for
reuse. Respect each platform's Terms of Service, copyright, and privacy. This
tool is for personal archival/backup; do not redistribute others' content.
"""

__version__ = "0.1.0"

from .platforms import detect_platform, Platform
from .core import download, download_many, info, list_formats
from .models import DownloadResult, MediaItem

__all__ = [
    "detect_platform",
    "Platform",
    "download",
    "download_many",
    "info",
    "list_formats",
    "DownloadResult",
    "MediaItem",
    "__version__",
]
