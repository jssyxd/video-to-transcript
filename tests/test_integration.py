"""End-to-End Integration Tests"""
import pytest
import os
from unittest.mock import patch, MagicMock, AsyncMock
from modules.asr_engine import Transcript, Segment
from modules.url_parser import parse_url, VideoType
from modules.output_formatter import to_txt, to_srt, to_markdown, to_json

@pytest.mark.asyncio
async def test_twitter_url_parsing():
    """测试Twitter URL处理"""
    url = "https://twitter.com/user/status/123456789"
    video_type, video_id = parse_url(url)

    assert video_type == VideoType.TWITTER
    assert video_id == "123456789"

@pytest.mark.asyncio
async def test_youtube_url_parsing():
    """测试YouTube URL处理"""
    url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    video_type, video_id = parse_url(url)

    assert video_type == VideoType.YOUTUBE
    assert video_id == "dQw4w9WgXcQ"

def test_output_formats_all():
    """测试各格式输出"""
    transcript = Transcript(
        segments=[
            Segment(start=0.0, end=1.5, text="Hello world"),
            Segment(start=1.5, end=3.0, text="This is a test")
        ],
        language="en",
        duration=3.0
    )

    txt = to_txt(transcript)
    assert "Hello world" in txt
    assert "This is a test" in txt

    srt = to_srt(transcript)
    assert "00:00:00,000 --> 00:00:01,500" in srt
    assert "Hello world" in srt

    md = to_markdown(transcript)
    assert "# Transcript" in md
    assert "**Language:** en" in md
    assert "Hello world" in md

    json_str = to_json(transcript)
    assert "Hello world" in json_str
    assert "language" in json_str
    assert "segments" in json_str

def test_full_text_concatenation():
    """测试完整文本拼接"""
    transcript = Transcript(
        segments=[
            Segment(start=0.0, end=1.0, text="First"),
            Segment(start=1.0, end=2.0, text="Second"),
            Segment(start=2.0, end=3.0, text="Third")
        ],
        language="en",
        duration=3.0
    )

    assert transcript.full_text() == "First Second Third"

def test_transcript_data_integrity():
    """测试Transcript数据完整性"""
    segments = [
        Segment(start=0.0, end=1.0, text="Hello"),
        Segment(start=1.0, end=2.0, text="World")
    ]
    transcript = Transcript(segments=segments, language="en", duration=2.0)

    assert len(transcript.segments) == 2
    assert transcript.language == "en"
    assert transcript.duration == 2.0
    assert transcript.full_text() == "Hello World"
