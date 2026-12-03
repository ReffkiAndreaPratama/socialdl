"""Thin wrapper around the `yt-dlp` CLI (and optional `gallery-dl`)."""

from __future__ import annotations

import json
import shutil
import subprocess
from typing import Optional


def find_ytdlp() -> Optional[str]:
    return shutil.which("yt-dlp") or shutil.which("youtube-dl")


def find_gallerydl() -> Optional[str]:
    return shutil.which("gallery-dl")


def find_ffmpeg() -> Optional[str]:
    return shutil.which("ffmpeg")


def require_ytdlp() -> str:
    p = find_ytdlp()
    if not p:
        raise RuntimeError(
            "yt-dlp not found. Install it: `pip install yt-dlp` or `pipx install yt-dlp`. "
            "ffmpeg is recommended for merging video+audio."
        )
    return p


def run_ytdlp(args: list, timeout: Optional[int] = None) -> subprocess.CompletedProcess:
    binary = require_ytdlp()
    return subprocess.run([binary, *args], capture_output=True, text=True, timeout=timeout)


def build_args(
    url: str,
    output_template: str,
    *,
    video: bool = True,
    audio_only: bool = False,
    format: Optional[str] = None,
    format_sort: Optional[str] = None,
    subtitles: bool = False,
    auto_subtitles: bool = False,
    thumbnails: bool = False,
    write_info_json: bool = False,
    write_description: bool = False,
    no_playlist: bool = True,
    playlist_items: Optional[str] = None,
    concurrent_fragments: int = 4,
    retries: int = 10,
    rate_limit: Optional[str] = None,
    proxy: Optional[str] = None,
    cookies: Optional[str] = None,
    cookies_from_browser: Optional[str] = None,
    extra_headers: Optional[list] = None,
    ffmpeg_location: Optional[str] = None,
    remux_video: Optional[str] = None,
    recode_video: Optional[str] = None,
    sleep_interval: Optional[int] = None,
    geo_bypass: bool = False,
    no_check_certificate: bool = False,
    ignore_errors: bool = False,
    quiet: bool = True,
) -> list:
    args: list = []

    if quiet:
        args += ["--no-warnings", "--quiet"]
    args += ["--no-progress"]
    args += ["--retries", str(retries)]
    args += ["--fragment-retries", str(retries)]
    args += ["--concurrent-fragments", str(max(1, concurrent_fragments))]

    # photos: don't fail on non-video; allow image downloads
    args += ["--no-check-certificate"] if no_check_certificate else []
    if ignore_errors:
        args += ["--ignore-errors"]
    if geo_bypass:
        args += ["--geo-bypass"]

    # output
    args += ["-o", output_template]

    # format
    if audio_only:
        args += ["-x", "--audio-format", "mp3", "--audio-quality", "0"]
    elif format:
        args += ["-f", format]
    elif video:
        # best video+audio merged
        args += ["-f", "bv*+ba/b", "--merge-output-format", "mp4"]
    if format_sort:
        args += ["-S", format_sort]
    if remux_video:
        args += ["--remux-video", remux_video]
    if recode_video:
        args += ["--recode-video", recode_video]

    # extras
    if subtitles:
        args += ["--write-subs"]
    if auto_subtitles:
        args += ["--write-auto-subs"]
    if subtitles or auto_subtitles:
        args += ["--sub-langs", "all"]
    if thumbnails:
        args += ["--write-thumbnail", "--embed-thumbnail"]
    if write_info_json:
        args += ["--write-info-json"]
    if write_description:
        args += ["--write-description"]

    # playlist
    if no_playlist:
        args += ["--no-playlist"]
    if playlist_items:
        args += ["--playlist-items", playlist_items]

    # network
    if rate_limit:
        args += ["--limit-rate", rate_limit]
    if proxy:
        args += ["--proxy", proxy]
    if cookies:
        args += ["--cookies", cookies]
    if cookies_from_browser:
        args += ["--cookies-from-browser", cookies_from_browser]
    if sleep_interval is not None:
        args += ["--sleep-interval", str(sleep_interval), "--max-sleep-interval", str(sleep_interval + 2)]
    if ffmpeg_location:
        args += ["--ffmpeg-location", ffmpeg_location]
    for h in (extra_headers or []):
        args += ["--add-header", h]

    args += ["--", url]
    return args


def info_json(url: str, **kwargs) -> Optional[dict]:
    """Fetch metadata without downloading (`--dump-json`)."""
    args = ["--dump-json", "--no-warnings", "--skip-download"]
    if kwargs.get("no_playlist", True):
        args += ["--no-playlist"]
    if kwargs.get("proxy"):
        args += ["--proxy", kwargs["proxy"]]
    if kwargs.get("cookies"):
        args += ["--cookies", kwargs["cookies"]]
    if kwargs.get("cookies_from_browser"):
        args += ["--cookies-from-browser", kwargs["cookies_from_browser"]]
    args += ["--", url]
    proc = run_ytdlp(args)
    if proc.returncode != 0 or not proc.stdout.strip():
        return None
    try:
        return json.loads(proc.stdout.strip().splitlines()[0])
    except json.JSONDecodeError:
        return None


def list_formats(url: str, **kwargs) -> str:
    args = ["--list-formats", "--no-warnings"]
    if kwargs.get("proxy"):
        args += ["--proxy", kwargs["proxy"]]
    args += ["--", url]
    proc = run_ytdlp(args)
    return proc.stdout + proc.stderr
