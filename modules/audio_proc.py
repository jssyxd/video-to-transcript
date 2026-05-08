"""Audio Processor - 音频预处理和标准化"""
import os
import subprocess
import asyncio
from typing import Optional

# Optional whisper import for language detection
try:
    import whisper
    WHISPER_AVAILABLE = True
except ImportError:
    whisper = None
    WHISPER_AVAILABLE = False

class AudioProcessError(Exception):
    """音频处理异常"""
    pass

def normalize_audio(audio_path: str, output_dir: str) -> str:
    """
    标准化音频格式

    Args:
        audio_path: 输入音频路径
        output_dir: 输出目录

    Returns:
        标准化后的音频路径 (16kHz, mono, 16-bit WAV)
    """
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "normalized.wav")

    cmd = [
        "ffmpeg",
        "-i", audio_path,
        "-acodec", "pcm_s16le",
        "-ar", "16000",
        "-ac", "1",
        "-y",
        output_path
    ]

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=False
        )

        if result.returncode != 0:
            raise AudioProcessError(f"FFmpeg normalize failed: {result.stderr}")

        return output_path

    except FileNotFoundError:
        raise AudioProcessError("ffmpeg not found")
    except Exception as e:
        raise AudioProcessError(f"normalize_audio failed: {e}")

def detect_audio_language(audio_path: str) -> str:
    """
    检测音频语种 (使用本地Whisper)

    Returns:
        语言代码如 'en', 'zh', 'ja', 'ko', etc.
    """
    if not WHISPER_AVAILABLE:
        return "en"
    try:
        model = whisper.load_model("base")
        result = model.transcribe(audio_path, task="langdetect")
        return result.get("language", "en")
    except Exception as e:
        return "en"

async def extract_audio_async(video_path: str, output_dir: str) -> str:
    """异步版本从视频提取音频"""
    cmd = [
        "ffmpeg",
        "-i", video_path,
        "-vn",
        "-acodec", "pcm_s16le",
        "-ar", "16000",
        "-ac", "1",
        "-y",
        os.path.join(output_dir, "audio.wav")
    ]

    try:
        result = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        _, stderr = await result.communicate()

        if result.returncode != 0:
            raise AudioProcessError(f"FFmpeg failed: {stderr.decode()}")

        audio_path = os.path.join(output_dir, "audio.wav")
        if not os.path.exists(audio_path):
            raise AudioProcessError("Audio file not created")

        return audio_path

    except FileNotFoundError:
        raise AudioProcessError("ffmpeg not found")
    except Exception as e:
        raise AudioProcessError(f"extract_audio_async failed: {e}")
