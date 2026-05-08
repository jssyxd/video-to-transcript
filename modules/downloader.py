"""Downloader - 下载视频/音频"""
import os
import asyncio
from pathlib import Path
from typing import Optional

class DownloadError(Exception):
    """下载失败异常"""
    pass

class FFmpegError(Exception):
    """FFmpeg执行失败异常"""
    pass

async def download_media(url: str, output_dir: str) -> str:
    """
    下载媒体文件

    Args:
        url: 视频URL
        output_dir: 输出目录

    Returns:
        下载的视频文件路径

    Raises:
        DownloadError: 下载失败
    """
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "video.mp4")

    cmd = [
        "yt-dlp",
        "-f", "best[ext=mp4]/best",
        "-o", output_path,
        "--no-playlist",
        "--no-warnings",
        url
    ]

    try:
        result = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await result.communicate()

        if result.returncode != 0:
            raise DownloadError(f"yt-dlp failed: {stderr.decode()}")

        if not os.path.exists(output_path):
            raise DownloadError(f"Downloaded file not found: {output_path}")

        return output_path

    except FileNotFoundError:
        raise DownloadError("yt-dlp not found. Please install: pip install yt-dlp")
    except Exception as e:
        raise DownloadError(f"Download failed: {e}")

async def extract_audio(video_path: str, output_dir: str) -> str:
    """
    从视频提取音频

    Args:
        video_path: 视频文件路径
        output_dir: 输出目录

    Returns:
        音频文件路径 (16kHz WAV格式)

    Raises:
        FFmpegError: FFmpeg执行失败
    """
    os.makedirs(output_dir, exist_ok=True)
    audio_path = os.path.join(output_dir, "audio.wav")

    cmd = [
        "ffmpeg",
        "-i", video_path,
        "-vn",
        "-acodec", "pcm_s16le",
        "-ar", "16000",
        "-ac", "1",
        "-y",
        audio_path
    ]

    try:
        result = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await result.communicate()

        if result.returncode != 0:
            raise FFmpegError(f"FFmpeg failed: {stderr.decode()}")

        if not os.path.exists(audio_path):
            raise FFmpegError(f"Audio file not created: {audio_path}")

        return audio_path

    except FileNotFoundError:
        raise FFmpegError("ffmpeg not found. Please install ffmpeg")
    except Exception as e:
        raise FFmpegError(f"Audio extraction failed: {e}")

def validate_url(url: str) -> bool:
    """验证URL格式"""
    import re
    youtube_patterns = [
        r'^https?://(www\.)?youtube\.com/',
        r'^https?://youtu\.be/',
    ]
    twitter_patterns = [
        r'^https?://(www\.)?twitter\.com/',
        r'^https?://x\.com/',
    ]

    for pattern in youtube_patterns + twitter_patterns:
        if re.match(pattern, url):
            return True
    return False