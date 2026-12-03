"""Data models."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class MediaItem:
    """A single downloaded media file."""

    path: str
    kind: str                      # "video" | "photo" | "audio" | "subtitle" | "thumbnail" | "metadata"
    url: Optional[str] = None
    title: Optional[str] = None
    platform: Optional[str] = None
    ext: Optional[str] = None
    filesize: Optional[int] = None


@dataclass
class DownloadResult:
    """Result of a download operation."""

    url: str
    success: bool
    platform: Optional[str] = None
    title: Optional[str] = None
    items: list = field(default_factory=list)   # list[MediaItem]
    error: Optional[str] = None
    raw_info: Optional[dict] = None             # yt-dlp info dict if available

    def to_dict(self) -> dict:
        return {
            "url": self.url,
            "success": self.success,
            "platform": self.platform,
            "title": self.title,
            "items": [vars(i) for i in self.items],
            "error": self.error,
        }
