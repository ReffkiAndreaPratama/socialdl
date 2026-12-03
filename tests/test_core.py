from socialdl.ytdlp import build_args
from socialdl.core import _safe_name, _collect_new
from socialdl.models import DownloadResult, MediaItem


def test_build_args_video():
    args = build_args("https://x.com/a/status/1", "out/%(title)s.%(ext)s", no_playlist=True, concurrent_fragments=4, retries=3)
    assert "-f" in args and "bv*+ba/b" in args
    assert "--merge-output-format" in args and "mp4" in args
    assert "--no-playlist" in args
    assert args[-1] == "https://x.com/a/status/1"
    assert args[args.index("-o") + 1] == "out/%(title)s.%(ext)s"
    assert args[args.index("--retries") + 1] == "3"


def test_build_args_audio_only():
    args = build_args("u", "o", audio_only=True, no_playlist=True)
    assert "-x" in args and "--audio-format" in args and "mp3" in args


def test_build_args_subtitles_thumbnails():
    args = build_args("u", "o", subtitles=True, auto_subtitles=True, thumbnails=True, no_playlist=True)
    assert "--write-subs" in args
    assert "--write-auto-subs" in args
    assert "--write-thumbnail" in args


def test_build_args_cookies_proxy_playlist():
    args = build_args("u", "o", no_playlist=False, playlist_items="1-10", proxy="http://p", cookies="c.txt", rate_limit="2M")
    assert "--no-playlist" not in args
    assert args[args.index("--playlist-items") + 1] == "1-10"
    assert args[args.index("--proxy") + 1] == "http://p"
    assert args[args.index("--cookies") + 1] == "c.txt"
    assert args[args.index("--limit-rate") + 1] == "2M"


def test_safe_name():
    assert _safe_name('a/b\\c:d*e?f"g<h>i|j') == "a_b_c_d_e_f_g_h_i_j"
    assert _safe_name("") == "download"
    assert _safe_name(".hidden") == "hidden"


def test_result_to_dict():
    r = DownloadResult(url="u", success=True, platform="youtube", title="t", items=[MediaItem(path="p", kind="video")])
    d = r.to_dict()
    assert d["success"] and d["platform"] == "youtube" and d["items"][0]["kind"] == "video"
