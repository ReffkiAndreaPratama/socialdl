# socialdl

Download **video & photo** from social media: **Instagram, YouTube, X (Twitter), Facebook, TikTok**.

## Honest scope

- This is a convenience wrapper around the open-source **[yt-dlp](https://github.com/yt-dlp/yt-dlp)** (+ optional **[gallery-dl](https://github.com/mikf/gallery-dl)** for pure-image posts) and **ffmpeg**. It does **not** re-implement platform extraction (which changes constantly); it needs a **current `yt-dlp`**.
- Platform support depends on `yt-dlp`'s current extractors and the site's anti-bot measures. Some posts may require **login cookies** (`--cookies` / `--cookies-from-browser`) or a **proxy**. Instagram/TikTok/X/Facebook often need a logged-in session.
- Pure-photo downloads are best-effort; `gallery-dl` helps. Install it optionally.

## Legal / ethical

Only download content you **own**, have **permission** for, or that is **licensed for reuse**. **Respect each platform's Terms of Service, copyright, and privacy.** This tool is for **personal archival/backup**. Do not redistribute others' content. Don't bypass paywalls or DRM. Some sites forbid scraping/downloading.

## Install

**Clone & ready-to-use:**
```bash
git clone https://github.com/ReffkiAndreaPratama/socialdl.git
cd socialdl
make install                      # venv + pip install -e . + yt-dlp + gallery-dl + ffmpeg check
make doctor                       # socialdl --doctor
# or manual:
python3 -m venv .venv && . .venv/bin/activate
pip install -e . && pip install yt-dlp gallery-dl
```
```bash
# or pip install git+https://github.com/ReffkiAndreaPratama/socialdl
# or Docker:
docker build -t socialdl . && docker run --rm -v "$PWD/downloads:/app/downloads" socialdl URL -o downloads
```
```bash
pip install -e .                 # local
pip install yt-dlp               # REQUIRED extractor (kept current)
pip install gallery-dl           # optional, better photos
# ffmpeg REQUIRED for merging video+audio:
#   apt install ffmpeg   |   brew install ffmpeg   |   winget install Gyan.FFmpeg

# optional HTTP API:
pip install -e ".[server]"

# check:
socialdl --doctor
```

## CLI

```bash
# single video (best quality, merged mp4)
socialdl "https://www.instagram.com/p/XXX/" -o downloads
socialdl "https://www.youtube.com/watch?v=XXX"
socialdl "https://x.com/user/status/123"
socialdl "https://www.facebook.com/watch/?v=123"
socialdl "https://www.tiktok.com/@user/video/123"

# audio only (mp3)
socialdl "https://www.youtube.com/watch?v=XXX" --audio-only

# photos only (image posts / albums)
socialdl "https://www.instagram.com/p/XXX/" --photos-only

# playlist / profile / album
socialdl "https://www.youtube.com/playlist?list=XXX" --yes-playlist
socialdl "https://www.tiktok.com/@user" --yes-playlist --playlist-items 1-10

# subtitles, thumbnails, metadata
socialdl URL --subtitles --auto-subtitles --thumbnails --write-info-json --write-description

# format selection
socialdl URL --format "bv*+ba/b" --format-sort "res:1080,ext:mp4"
socialdl URL --list-formats

# metadata only
socialdl URL --info

# batch + concurrency
socialdl a b c --concurrent 4
socialdl URL --batch urls.txt --concurrent 8

# logged-in content (use a cookies file you exported; never share it)
socialdl URL --cookies cookies.txt
socialdl URL --cookies-from-browser chrome

# network
socialdl URL --proxy http://127.0.0.1:7890 --rate-limit 2M --retries 10 --sleep-interval 1

# machine output
socialdl URL --json
```

Output layout: `downloads/<platform>/<uploader>/<title> [<id>].<ext>`.

## Library

```python
import socialdl

res = socialdl.download("https://www.tiktok.com/@user/video/123", "downloads", thumbnails=True, subtitles=True)
print(res.success, res.title, [i.path for i in res.items], res.error)

# many concurrently
results = socialdl.download_many(urls, "downloads", max_workers=4)

# photos
res = socialdl.download(url, "downloads", photos_only=True)

# metadata
meta = socialdl.info(url)
print(socialdl.detect_platform(url).label)   # Instagram / YouTube / X (Twitter) / Facebook / TikTok
print(socialdl.list_formats(url))
```

## HTTP API (`socialdl[server]`)

```bash
python -m socialdl.server        # uvicorn on 127.0.0.1:8080
# or: socialdl-server
```
Endpoints: `GET /health`, `GET /platforms`, `GET /platform?url=`, `GET /info?url=`, `GET /formats?url=`, `POST /download` `{url, output_dir, audio_only, photos_only, format, subtitles, thumbnails, no_playlist, proxy, cookies, cookies_from_browser}`.

## Supported platforms

`instagram.com`, `youtube.com` / `youtu.be`, `x.com` / `twitter.com`, `facebook.com` / `fb.watch`, `tiktok.com` (+ many more via `yt-dlp`, which supports 1000+ sites).

## License

MIT. Respect upstream licenses of `yt-dlp`/`gallery-dl`/`ffmpeg`.
