import pytest
from modules.output_formatter import to_txt, to_srt, to_markdown, to_json
from modules.asr_engine import Transcript, Segment

def test_to_txt():
    """测试TXT格式输出"""
    transcript = Transcript(
        segments=[Segment(start=0.0, end=1.0, text="Hello world")],
        language="en",
        duration=1.0
    )
    result = to_txt(transcript)
    assert "Hello world" in result

def test_to_srt():
    """测试SRT格式输出"""
    transcript = Transcript(
        segments=[Segment(start=0.0, end=1.5, text="Hello world")],
        language="en",
        duration=1.5
    )
    result = to_srt(transcript)
    assert "1" in result
    assert "00:00:00,000" in result
    assert "00:00:01,500" in result
    assert "Hello world" in result

def test_to_markdown():
    """测试Markdown格式输出"""
    transcript = Transcript(
        segments=[Segment(start=0.0, end=1.0, text="Hello world")],
        language="en",
        duration=1.0
    )
    result = to_markdown(transcript)
    assert "# Transcript" in result
    assert "Hello world" in result

def test_to_json():
    """测试JSON格式输出"""
    transcript = Transcript(
        segments=[Segment(start=0.0, end=1.0, text="Hello world")],
        language="en",
        duration=1.0
    )
    result = to_json(transcript)
    assert "Hello world" in result
    assert "language" in result

def test_to_json_not_pretty():
    """测试紧凑JSON输出"""
    transcript = Transcript(
        segments=[Segment(start=0.0, end=1.0, text="Hello")],
        language="en",
        duration=1.0
    )
    result = to_json(transcript, pretty=False)
    assert "\n" not in result