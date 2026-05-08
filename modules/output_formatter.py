"""Output Formatter - 多格式输出"""
import json
from .asr_engine import Transcript

def to_txt(transcript: Transcript) -> str:
    """转换为纯文本格式"""
    lines = []
    for segment in transcript.segments:
        lines.append(segment.text)
    return "\n".join(lines)

def to_srt(transcript: Transcript) -> str:
    """转换为SRT字幕格式"""
    lines = []
    for i, segment in enumerate(transcript.segments, 1):
        start_ts = format_srt_timestamp(segment.start)
        end_ts = format_srt_timestamp(segment.end)

        lines.append(f"{i}")
        lines.append(f"{start_ts} --> {end_ts}")
        lines.append(segment.text)
        lines.append("")

    return "\n".join(lines)

def to_markdown(transcript: Transcript, title: str = "Transcript") -> str:
    """转换为Markdown格式"""
    lines = [
        f"# {title}",
        "",
        f"**Language:** {transcript.language}",
        f"**Duration:** {format_duration(transcript.duration)}",
        "",
        "---",
        ""
    ]

    for segment in transcript.segments:
        timestamp = format_timestamp(segment.start)
        lines.append(f"**[{timestamp}]** {segment.text}")
        lines.append("")

    return "\n".join(lines)

def to_json(transcript: Transcript, pretty: bool = True) -> str:
    """转换为JSON格式"""
    data = {
        "language": transcript.language,
        "duration": transcript.duration,
        "segments": [
            {
                "start": s.start,
                "end": s.end,
                "text": s.text
            }
            for s in transcript.segments
        ]
    }

    if pretty:
        return json.dumps(data, ensure_ascii=False, indent=2)
    return json.dumps(data, ensure_ascii=False)

def format_srt_timestamp(seconds: float) -> str:
    """格式化为SRT时间戳 HH:MM:SS,mmm"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

def format_timestamp(seconds: float) -> str:
    """格式化为可读时间戳 MM:SS"""
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{minutes:02d}:{secs:02d}"

def format_duration(seconds: float) -> str:
    """格式化为可读时长"""
    if seconds < 60:
        return f"{seconds:.0f}s"
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    if minutes < 60:
        return f"{minutes}m {secs}s"
    hours = int(minutes // 60)
    minutes = minutes % 60
    return f"{hours}h {minutes}m"