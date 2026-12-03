"""Core download logic."""

from __future__ import annotations

import concurrent.futures
import json
import os
import re
import shutil
import subprocess
from typing import Optional

from .models import DownloadResult, MediaItem
from .platforms import detect_platform
from .ytdlp import (
    build_args,
    find_ffmpeg,
    find_gallerydl,
    info_json,
    list_formats,
    require_ytdlp,
    run_ytdlp,
)

MEDIA_EXTS = {".mp4", ".mkv", ".webm", ".mov", ".avi", ".flv", ".m4v", ".3gp", ".ts",
              ".jpg", ".jpeg", ".png", ".webp", ".gif", ".heic", ".bmp",
              ".mp3", ".m4a", ".opus", ".ogg", ".wav", ".aac", ".flac",
              ".srt", ".vtt", ".ass", ".lrc", ".json", ".txt", ".description"}


def _safe_name(name: str) -> str:
    name = re.sub(r'[\\/:*?"<>|]', "_", name or "download").strip().strip(".")
    return name[:180] or "download"


def _snapshot_files(root: str) -> set:
    out = set()
    for dirpath, _dirs, files in os.walk(root):
        for f in files:
            out.add(os.path.join(dirpath, f))
    return out


def _collect_new(before: set, after: set, platform: str, title: Optional[str], url: str) -> list:
    items = []
    for path in sorted(after - before):
        ext = os.path.splitext(path)[1].lower()
        kind = "video"
        if ext in {".jpg", ".jpeg", ".png", ".webp", ".gif", ".heic", ".bmp"}:
            kind = "photo"
        elif ext in {".mp3", ".m4a", ".opus", ".ogg", ".wav", ".aac", ".flac"}:
            kind = "audio"
        elif ext in {".srt", ".vtt", ".ass", ".lrc"}:
            kind = "subtitle"
        elif ext == ".json":
            kind = "metadata"
        elif ext in {".jpg", ".png", ".webp"}:
            kind = "thumbnail"
        elif ext in {".txt", ".description"}:
            kind = "metadata"
        try:
            size = os.path.getsize(path)
        except OSError:
            size = None
        items.append(MediaItem(path=path, kind=kind, url=url, title=title, platform=platform, ext=ext, filesize=size))
    return items


def download(
    url: str,
    output_dir: str = "downloads",
    *,
    video: bool = True,
    audio_only: bool = False,
    photos_only: bool = False,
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
    sleep_interval: Optional[int] = None,
    no_check_certificate: bool = False,
    ignore_errors: bool = False,
    output_template: Optional[str] = None,
    photo_fallback_gallerydl: bool = True,
    timeout: Optional[int] = None,
) -> DownloadResult:
    """Download media from a social-media URL.

    Returns a `DownloadResult`. `photos_only` uses `gallery-dl` if available
    (better for pure-image posts) and falls back to `yt-dlp`.
    """
    platform = detect_platform(url).value
    os.makedirs(output_dir, exist_ok=True)

    # ---- photos-only path ----
    if photos_only:
        return _download_photos(url, output_dir, platform, proxy=proxy, cookies=cookies,
                                cookies_from_browser=cookies_from_browser, no_check_certificate=no_check_certificate,
                                photo_fallback_gallerydl=photo_fallback_gallerydl, timeout=timeout)

    # ---- metadata for title ----
    meta = info_json(url, no_playlist=no_playlist, proxy=proxy, cookies=cookies, cookies_from_browser=cookies_from_browser)
    title = (meta or {}).get("title")

    # ---- build output template ----
    if output_template is None:
        # per-platform subfolder + title + id
        output_template = os.path.join(
            output_dir, platform, "%(uploader|unknown)s",
            "%(title).150B [%(id)s].%(ext)s"
        )
    else:
        output_template = os.path.join(output_dir, output_template)

    # ensure base dir for snapshot
    snap_root = os.path.abspath(output_dir)
    before = _snapshot_files(snap_root)

    args = build_args(
        url, output_template,
        video=video and not audio_only,
        audio_only=audio_only,
        format=format, format_sort=format_sort,
        subtitles=subtitles, auto_subtitles=auto_subtitles,
        thumbnails=thumbnails, write_info_json=write_info_json, write_description=write_description,
        no_playlist=no_playlist, playlist_items=playlist_items,
        concurrent_fragments=concurrent_fragments, retries=retries,
        rate_limit=rate_limit, proxy=proxy, cookies=cookies, cookies_from_browser=cookies_from_browser,
        extra_headers=extra_headers, sleep_interval=sleep_interval,
        no_check_certificate=no_check_certificate, ignore_errors=ignore_errors,
        ffmpeg_location=find_ffmpeg(),
    )

    try:
        require_ytdlp()
        proc = run_ytdlp(args, timeout=timeout)
    except Exception as e:
        return DownloadResult(url=url, success=False, platform=platform, title=title, error=str(e))

    after = _snapshot_files(snap_root)
    items = _collect_new(before, after, platform, title, url)

    # photo fallback: yt-dlp may skip pure-image posts
    if not items and photo_fallback_gallerydl and not audio_only:
        photo_res = _download_photos(url, output_dir, platform, proxy=proxy, cookies=cookies,
                                     cookies_from_browser=cookies_from_browser, no_check_certificate=no_check_certificate,
                                     photo_fallback_gallerydl=True, timeout=timeout)
        if photo_res.success and photo_res.items:
            return photo_res

    success = proc.returncode == 0 and (bool(items) or ignore_errors)
    error = None if success else (proc.stderr.strip()[-2000:] or "download failed")
    return DownloadResult(url=url, success=success, platform=platform, title=title, items=items, error=error, raw_info=meta)


def _download_photos(url: str, output_dir: str, platform: str, **kw) -> DownloadResult:
    """Download pure-image posts. Prefer `gallery-dl`, fall back to `yt-dlp`."""
    os.makedirs(output_dir, exist_ok=True)
    target_dir = os.path.join(output_dir, platform, "photos")
    os.makedirs(target_dir, exist_ok=True)
    snap_root = os.path.abspath(output_dir)
    before = _snapshot_files(snap_root)

    gallery = find_gallerydl() if kw.get("photo_fallback_gallerydl", True) else None
    if gallery:
        args = [gallery, "-d", target_dir, "--no-mtime"]
        if kw.get("proxy"):
            args += ["--proxy", kw["proxy"]]
        if kw.get("cookies"):
            args += ["--cookies", kw["cookies"]]
        args += [url]
        try:
            proc = subprocess.run(args, capture_output=True, text=True, timeout=kw.get("timeout"))
        except Exception as e:
            return DownloadResult(url=url, success=False, platform=platform, error=str(e))
        after = _snapshot_files(snap_root)
        items = _collect_new(before, after, platform, None, url)
        if items:
            return DownloadResult(url=url, success=True, platform=platform, items=items)
        # fall through to yt-dlp

    # yt-dlp fallback for images
    out = os.path.join(target_dir, "%(title).150B [%(id)s].%(ext)s")
    args = ["--no-warnings", "--quiet", "--no-progress", "--no-playlist",
            "-o", out, "--write-thumbnail", url]
    if kw.get("no_check_certificate"):
        args = ["--no-check-certificate", *args]
    try:
        proc = run_ytdlp(args, timeout=kw.get("timeout"))
    except Exception as e:
        return DownloadResult(url=url, success=False, platform=platform, error=str(e))
    after = _snapshot_files(snap_root)
    items = _collect_new(before, after, platform, None, url)
    success = bool(items)
    return DownloadResult(url=url, success=success, platform=platform, items=items,
                          error=None if success else (proc.stderr.strip()[-1000:] or "no media found"))


def download_many(urls: list, output_dir: str = "downloads", max_workers: int = 4, **kwargs) -> list:
    """Download many URLs concurrently."""
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, max_workers)) as ex:
        futures = {ex.submit(download, u, output_dir, **kwargs): u for u in urls}
        for fut in concurrent.futures.as_completed(futures):
            try:
                results.append(fut.result())
            except Exception as e:
                results.append(DownloadResult(url=futures[fut], success=False, error=str(e)))
    return results


def info(url: str, **kwargs) -> Optional[dict]:
    """Fetch metadata without downloading."""
    return info_json(url, **kwargs)


def list_formats(url: str, **kwargs) -> str:  # noqa: F811 (re-export)
    from .ytdlp import list_formats as _lf
    return _lf(url, **kwargs)
