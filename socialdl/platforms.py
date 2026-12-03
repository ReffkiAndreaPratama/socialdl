"""Detect social-media platform from a URL."""

from __future__ import annotations

import enum
import re
from urllib.parse import urlparse


class Platform(enum.Enum):
    INSTAGRAM = "instagram"
    YOUTUBE = "youtube"
    X = "x"            # formerly Twitter
    FACEBOOK = "facebook"
    TIKTOK = "tiktok"
    OTHER = "other"

    @property
    def label(self) -> str:
        return {
            Platform.INSTAGRAM: "Instagram",
            Platform.YOUTUBE: "YouTube",
            Platform.X: "X (Twitter)",
            Platform.FACEBOOK: "Facebook",
            Platform.TIKTOK: "TikTok",
            Platform.OTHER: "Other",
        }[self]


_PATTERNS = [
    (Platform.INSTAGRAM, re.compile(r"(^|\.)instagram\.com$", re.I)),
    (Platform.YOUTUBE, re.compile(r"(^|\.)(youtube\.com|youtu\.be|youtube-nocookie\.com)$", re.I)),
    (Platform.X, re.compile(r"(^|\.)(x\.com|twitter\.com|t\.co)$", re.I)),
    (Platform.FACEBOOK, re.compile(r"(^|\.)(facebook\.com|fb\.watch|fb\.com|m\.facebook\.com)$", re.I)),
    (Platform.TIKTOK, re.compile(r"(^|\.)(tiktok\.com|vm\.tiktok\.com|vt\.tiktok\.com)$", re.I)),
]


def detect_platform(url: str) -> Platform:
    """Return the platform for a URL."""
    if not url:
        return Platform.OTHER
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url):
        url = "https://" + url
    try:
        host = urlparse(url).netloc.lower().split("@")[-1].split(":")[0]
    except Exception:
        return Platform.OTHER
    if host.startswith("www."):
        host = host[4:]
    for platform, pattern in _PATTERNS:
        if pattern.search(host):
            return platform
    return Platform.OTHER


def is_supported(url: str) -> bool:
    return detect_platform(url) is not Platform.OTHER
