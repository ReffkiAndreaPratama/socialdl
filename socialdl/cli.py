"""Command-line interface: `socialdl`."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import download, download_many, info, list_formats
from .platforms import detect_platform
from .ytdlp import find_ffmpeg, find_gallerydl, find_ytdlp


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="socialdl",
        description="Download video & photo from social media (Instagram, YouTube, X, Facebook, TikTok). "
                    "Powered by yt-dlp + ffmpeg. Only download content you own or have permission to use; respect ToS & copyright.",
    )
    p.add_argument("urls", nargs="*", help="One or more URLs (or use --batch file).")
    p.add_argument("-o", "--output", default="downloads", help="Output directory. Default: downloads")
    p.add_argument("--output-template", default=None, help="yt-dlp output template.")
    p.add_argument("--audio-only", action="store_true", help="Extract audio to MP3.")
    p.add_argument("--photos-only", action="store_true", help="Download images only (pure photo posts).")
    p.add_argument("--format", default=None, help="yt-dlp format selector, e.g. 'best' or 'bv*+ba/b'.")
    p.add_argument("--format-sort", default=None, help="yt-dlp -S sort string.")
    p.add_argument("--no-playlist", dest="no_playlist", action="store_true", default=True, help="Download only single item. (default)")
    p.add_argument("--yes-playlist", dest="no_playlist", action="store_false", help="Download entire playlist/album/profile.")
    p.add_argument("--playlist-items", default=None, help="Playlist items, e.g. '1-10' or '1,3,5'.")
    p.add_argument("--subtitles", action="store_true", help="Write subtitles.")
    p.add_argument("--auto-subtitles", action="store_true", help="Write auto-generated subtitles.")
    p.add_argument("--thumbnails", action="store_true", help="Save + embed thumbnails.")
    p.add_argument("--write-info-json", action="store_true", help="Save metadata JSON.")
    p.add_argument("--write-description", action="store_true", help="Save description file.")
    p.add_argument("--concurrent-fragments", type=int, default=4, help="Parallel fragment downloads.")
    p.add_argument("--concurrent", type=int, default=4, help="Parallel URLs.")
    p.add_argument("--retries", type=int, default=10, help="Retries per download.")
    p.add_argument("--rate-limit", default=None, help="Rate limit, e.g. '2M'.")
    p.add_argument("--sleep-interval", type=int, default=None, help="Sleep seconds between requests.")
    p.add_argument("--proxy", default=None, help="Proxy URL.")
    p.add_argument("--cookies", default=None, help="Cookies file (for logged-in content).")
    p.add_argument("--cookies-from-browser", default=None, help="Browser to read cookies from (e.g. chrome, firefox).")
    p.add_argument("--no-check-certificate", action="store_true", help="Skip TLS verification.")
    p.add_argument("--ignore-errors", action="store_true", help="Continue on errors.")
    p.add_argument("--no-gallerydl", action="store_true", help="Disable gallery-dl photo fallback.")
    p.add_argument("--batch", default=None, help="File with URLs (one per line); added to urls.")
    p.add_argument("--timeout", type=int, default=None, help="Per-download timeout seconds.")
    # actions
    p.add_argument("--info", action="store_true", help="Print metadata JSON; don't download.")
    p.add_argument("--list-formats", action="store_true", help="List available formats; don't download.")
    p.add_argument("--json", action="store_true", help="Output JSON result.")
    p.add_argument("--doctor", action="store_true", help="Check yt-dlp/ffmpeg/gallery-dl and exit.")
    p.add_argument("--version", action="version", version=f"socialdl {__version__}")
    return p


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)

    if args.doctor:
        print("socialdl", __version__)
        print("yt-dlp:", find_ytdlp() or "MISSING (pip install yt-dlp)")
        print("ffmpeg:", find_ffmpeg() or "MISSING (apt install ffmpeg / brew install ffmpeg)")
        print("gallery-dl:", find_gallerydl() or "not installed (optional, for photos)")
        return 0

    urls = list(args.urls)
    if args.batch:
        try:
            with open(args.batch, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#"):
                        urls.append(line)
        except OSError as e:
            print(f"error reading batch file: {e}", file=sys.stderr)
            return 2

    # --info / --list-formats
    if args.info:
        out = [info(u, no_playlist=args.no_playlist, proxy=args.proxy, cookies=args.cookies,
                    cookies_from_browser=args.cookies_from_browser) for u in urls]
        print(json.dumps(out if len(out) > 1 else out[0], indent=2, ensure_ascii=False, default=str))
        return 0
    if args.list_formats:
        for u in urls:
            print(f"# {u}")
            print(list_formats(u, proxy=args.proxy))
        return 0

    common = dict(
        output_dir=args.output,
        audio_only=args.audio_only,
        photos_only=args.photos_only,
        format=args.format, format_sort=args.format_sort,
        subtitles=args.subtitles, auto_subtitles=args.auto_subtitles,
        thumbnails=args.thumbnails, write_info_json=args.write_info_json, write_description=args.write_description,
        no_playlist=args.no_playlist, playlist_items=args.playlist_items,
        concurrent_fragments=args.concurrent_fragments, retries=args.retries,
        rate_limit=args.rate_limit, sleep_interval=args.sleep_interval, proxy=args.proxy,
        cookies=args.cookies, cookies_from_browser=args.cookies_from_browser,
        no_check_certificate=args.no_check_certificate, ignore_errors=args.ignore_errors,
        output_template=args.output_template,
        photo_fallback_gallerydl=not args.no_gallerydl,
        timeout=args.timeout,
    )

    if len(urls) == 1:
        results = [download(urls[0], **common)]
    else:
        results = download_many(urls, max_workers=args.concurrent, **common)

    if args.json:
        print(json.dumps([r.to_dict() for r in results], indent=2, ensure_ascii=False, default=str))
    else:
        for r in results:
            plat = detect_platform(r.url).label
            if r.success:
                print(f"✓ [{plat}] {r.title or r.url}")
                for item in r.items:
                    print(f"    {item.kind:9s} {item.path}")
            else:
                print(f"✗ [{plat}] {r.url}\n    error: {r.error}", file=sys.stderr)

    return 0 if all(r.success for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
