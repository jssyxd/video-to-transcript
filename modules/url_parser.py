"""URL Parser - 识别输入类型并提取视频信息"""
import os
from enum import Enum
from typing import Optional
import re

class VideoType(Enum):
    YOUTUBE = "youtube"
    TWITTER = "twitter"
    LOCAL = "local"

def parse_url(url: str) -> tuple[VideoType, str]:
    """
    解析URL，返回 (VideoType, video_id_or_path)

    Examples:
        >>> parse_url("https://www.youtube.com/watch?v=abc")
        (VideoType.YOUTUBE, "abc")
        >>> parse_url("/path/to/video.mp4")
        (VideoType.LOCAL, "/path/to/video.mp4")
    """
    if is_youtube_url(url):
        return (VideoType.YOUTUBE, extract_youtube_id(url))
    elif is_twitter_url(url):
        return (VideoType.TWITTER, extract_twitter_id(url))
    elif url.startswith('/') or (not url.startswith('http://') and not url.startswith('https://')):
        # Local file path (absolute or relative)
        return (VideoType.LOCAL, url)
    else:
        raise ValueError(f"Unknown URL type: {url}")

def is_youtube_url(url: str) -> bool:
    """判断是否为YouTube URL"""
    patterns = [
        r'^https?://(www\.)?youtube\.com/watch\?v=',
        r'^https?://youtu\.be/',
        r'^https?://(www\.)?youtube\.com/shorts/',
        r'^https?://(www\.)?youtube\.com/live/',
    ]
    return any(re.match(pattern, url) for pattern in patterns)

def is_twitter_url(url: str) -> bool:
    """判断是否为Twitter/X URL"""
    patterns = [
        r'^https?://(www\.)?twitter\.com/',
        r'^https?://x\.com/',
    ]
    return any(re.match(pattern, url) for pattern in patterns)

def extract_youtube_id(url: str) -> str:
    """从YouTube URL提取视频ID"""
    patterns = [
        r'(?:v=|/shorts/)([a-zA-Z0-9_-]+)',
        r'youtu\.be/([a-zA-Z0-9_-]+)',
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    raise ValueError(f"Cannot extract YouTube ID from: {url}")

def extract_twitter_id(url: str) -> str:
    """从Twitter URL提取推文ID"""
    match = re.search(r'status/(\d+)', url)
    if match:
        return match.group(1)
    raise ValueError(f"Cannot extract Twitter ID from: {url}")

def extract_video_id(url: str) -> Optional[str]:
    """通用视频ID提取"""
    try:
        _, video_id = parse_url(url)
        return video_id
    except ValueError:
        return None