import pytest
from modules.url_parser import parse_url, VideoType

def test_parse_youtube_url():
    url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    video_type, video_id = parse_url(url)
    assert video_type == VideoType.YOUTUBE
    assert video_id == "dQw4w9WgXcQ"

def test_parse_youtube_short_url():
    url = "https://youtu.be/dQw4w9WgXcQ"
    video_type, video_id = parse_url(url)
    assert video_type == VideoType.YOUTUBE
    assert video_id == "dQw4w9WgXcQ"

def test_parse_twitter_url():
    url = "https://twitter.com/user/status/123456789"
    video_type, video_id = parse_url(url)
    assert video_type == VideoType.TWITTER
    assert video_id == "123456789"

def test_parse_x_url():
    url = "https://x.com/user/status/123456789"
    video_type, video_id = parse_url(url)
    assert video_type == VideoType.TWITTER
    assert video_id == "123456789"

def test_is_local_file():
    url = "/path/to/video.mp4"
    video_type, video_id = parse_url(url)
    assert video_type == VideoType.LOCAL

def test_is_twitter_url():
    assert parse_url("https://twitter.com/user/status/123")[0] == VideoType.TWITTER
    assert parse_url("https://x.com/user/status/123")[0] == VideoType.TWITTER

def test_is_youtube_url():
    assert parse_url("https://www.youtube.com/watch?v=abc")[0] == VideoType.YOUTUBE
    assert parse_url("https://youtu.be/abc")[0] == VideoType.YOUTUBE
    assert parse_url("https://youtube.com/shorts/abc")[0] == VideoType.YOUTUBE