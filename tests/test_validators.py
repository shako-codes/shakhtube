from src.main_window import MainWindow


def test_valid_youtube_watch_url():

    assert MainWindow.is_valid_youtube_url(
        "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    )


def test_valid_youtube_short_url():

    assert MainWindow.is_valid_youtube_url(
        "https://youtu.be/dQw4w9WgXcQ"
    )


def test_valid_youtube_shorts_url():

    assert MainWindow.is_valid_youtube_url(
        "https://www.youtube.com/shorts/dQw4w9WgXcQ"
    )


def test_invalid_url():

    assert not MainWindow.is_valid_youtube_url(
        "https://example.com"
    )


def test_invalid_video_id():

    assert not MainWindow.is_valid_youtube_url(
        "https://youtube.com/watch?v=123"
    )