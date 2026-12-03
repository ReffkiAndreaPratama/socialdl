from socialdl.platforms import detect_platform, Platform, is_supported


def test_instagram():
    assert detect_platform("https://www.instagram.com/p/ABC123/") is Platform.INSTAGRAM
    assert detect_platform("https://instagram.com/reel/xyz") is Platform.INSTAGRAM


def test_youtube():
    assert detect_platform("https://www.youtube.com/watch?v=abc") is Platform.YOUTUBE
    assert detect_platform("https://youtu.be/abc") is Platform.YOUTUBE


def test_x():
    assert detect_platform("https://x.com/user/status/123") is Platform.X
    assert detect_platform("https://twitter.com/user/status/123") is Platform.X


def test_facebook():
    assert detect_platform("https://www.facebook.com/watch/?v=123") is Platform.FACEBOOK
    assert detect_platform("https://fb.watch/abc/") is Platform.FACEBOOK


def test_tiktok():
    assert detect_platform("https://www.tiktok.com/@user/video/123") is Platform.TIKTOK
    assert detect_platform("https://vm.tiktok.com/abc/") is Platform.TIKTOK


def test_other():
    assert detect_platform("https://example.com/") is Platform.OTHER
    assert not is_supported("https://example.com/")


def test_no_scheme():
    assert detect_platform("www.tiktok.com/@user/video/1") is Platform.TIKTOK
