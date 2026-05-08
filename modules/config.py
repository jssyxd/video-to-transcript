"""Configuration management"""
import os
import yaml
from dataclasses import dataclass, field
from typing import List, Optional
from pathlib import Path

@dataclass
class GroqConfig:
    api_key: str = ""
    model: str = "whisper-large-v3"
    base_url: str = "https://api.groq.com/openai/v1"

@dataclass
class MinimaxConfig:
    api_key: str = ""
    model: str = "minimax-text-01"
    base_url: str = "https://api.minimaxi.com/v1"

@dataclass
class ASREngineConfig:
    type: str = "groq"
    model: str = "whisper-large-v3"

@dataclass
class AudioConfig:
    sample_rate: int = 16000
    channels: int = 1
    format: str = "wav"

@dataclass
class OutputConfig:
    default_format: str = "txt"
    formats: List[str] = field(default_factory=lambda: ["txt", "srt", "md", "json"])

@dataclass
class DownloadConfig:
    output_dir: str = "./downloads"
    temp_dir: str = "./temp"

@dataclass
class FFmpegConfig:
    path: str = "ffmpeg"

@dataclass
class Config:
    groq: GroqConfig = field(default_factory=GroqConfig)
    minimax: MinimaxConfig = field(default_factory=MinimaxConfig)
    asr: List[ASREngineConfig] = field(default_factory=list)
    audio: AudioConfig = field(default_factory=AudioConfig)
    output: OutputConfig = field(default_factory=OutputConfig)
    download: DownloadConfig = field(default_factory=DownloadConfig)
    ffmpeg: FFmpegConfig = field(default_factory=FFmpegConfig)

_config: Optional[Config] = None

def load_config(config_path: str = "config.yaml") -> Config:
    """加载配置文件"""
    path = Path(config_path)

    if not path.exists():
        return Config()

    with open(path, 'r', encoding='utf-8') as f:
        data = yaml.safe_load(f) or {}

    def replace_env(value):
        if isinstance(value, str) and value.startswith("${") and value.endswith("}"):
            env_var = value[2:-1]
            return os.getenv(env_var, "")
        return value

    def replace_env_in_dict(d):
        if isinstance(d, dict):
            return {k: replace_env_in_dict(v) for k, v in d.items()}
        return replace_env(d)

    data = replace_env_in_dict(data)

    config = Config()

    if "api" in data:
        if "groq" in data["api"]:
            config.groq = GroqConfig(**data["api"]["groq"])
        if "minimax" in data["api"]:
            config.minimax = MinimaxConfig(**data["api"]["minimax"])

    if "asr" in data and "engines" in data["asr"]:
        config.asr = [ASREngineConfig(**e) for e in data["asr"]["engines"]]

    if "audio" in data:
        config.audio = AudioConfig(**data["audio"])

    if "output" in data:
        config.output = OutputConfig(**data["output"])

    if "download" in data:
        config.download = DownloadConfig(**data["download"])

    if "ffmpeg" in data:
        config.ffmpeg = FFmpegConfig(**data["ffmpeg"])

    return config

def get_config() -> Config:
    """获取全局配置实例"""
    global _config
    if _config is None:
        _config = load_config()
    return _config