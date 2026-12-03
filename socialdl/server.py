"""Optional HTTP API (install `socialdl[server]`)."""

from __future__ import annotations

from typing import Optional

from fastapi import FastAPI
from pydantic import BaseModel

from .core import download, info, list_formats
from .platforms import Platform, detect_platform
from .ytdlp import find_ffmpeg, find_ytdlp

app = FastAPI(title="socialdl", version="0.1.0")


class DownloadRequest(BaseModel):
    url: str
    output_dir: str = "downloads"
    audio_only: bool = False
    photos_only: bool = False
    format: Optional[str] = None
    subtitles: bool = False
    thumbnails: bool = False
    no_playlist: bool = True
    proxy: Optional[str] = None
    cookies: Optional[str] = None
    cookies_from_browser: Optional[str] = None


@app.get("/health")
def health():
    return {"status": "ok", "yt_dlp": bool(find_ytdlp()), "ffmpeg": bool(find_ffmpeg())}


@app.get("/platforms")
def platforms():
    return {"platforms": [p.value for p in Platform], "labels": {p.value: p.label for p in Platform}}


@app.get("/platform")
def platform(url: str):
    p = detect_platform(url)
    return {"url": url, "platform": p.value, "label": p.label, "supported": p is not Platform.OTHER}


@app.get("/info")
def info_endpoint(url: str, proxy: Optional[str] = None, cookies: Optional[str] = None):
    return info(url, proxy=proxy, cookies=cookies)


@app.get("/formats")
def formats(url: str, proxy: Optional[str] = None):
    return {"url": url, "formats": list_formats(url, proxy=proxy)}


@app.post("/download")
def download_endpoint(req: DownloadRequest):
    result = download(
        req.url, req.output_dir,
        audio_only=req.audio_only, photos_only=req.photos_only,
        format=req.format, subtitles=req.subtitles, thumbnails=req.thumbnails,
        no_playlist=req.no_playlist, proxy=req.proxy, cookies=req.cookies,
        cookies_from_browser=req.cookies_from_browser,
    )
    return result.to_dict()


def run(host: str = "127.0.0.1", port: int = 8080):
    import uvicorn
    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    run()
