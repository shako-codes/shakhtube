
from src.clipboard_monitor import ClipboardMonitor


def test_valid_youtube_url():

    assert ClipboardMonitor.YOUTUBE_PATTERN.match(
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    )


def test_short_youtube_url():

    assert ClipboardMonitor.YOUTUBE_PATTERN.match(
        "https://youtu.be/dQw4w9WgXcQ"
    )


def test_invalid_url():

    assert not ClipboardMonitor.YOUTUBE_PATTERN.match(
        "https://example.com"
    )


def test_invalid_video_id():

    assert not ClipboardMonitor.YOUTUBE_PATTERN.match(
        "https://youtube.com/watch?v=123"
    )
