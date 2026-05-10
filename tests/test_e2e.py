import pytest
import subprocess
import sys
import os
from pathlib import Path
from unittest.mock import patch, MagicMock

def test_config_groq_defaults():
    """测试Groq配置默认值"""
    from modules.config import GroqConfig
    config = GroqConfig()
    assert config.model == "whisper-large-v3"
    assert config.base_url == "https://api.groq.com/openai/v1"

def test_config_minimax_defaults():
    """测试Minimax配置默认值"""
    from modules.config import MinimaxConfig
    config = MinimaxConfig()
    assert config.model == "minimax-text-01"
    assert config.base_url == "https://api.minimaxi.com/v1"

def test_config_load_empty():
    """测试加载不存在的配置文件"""
    from modules.config import load_config
    config = load_config("nonexistent.yaml")
    assert config.groq.model == "whisper-large-v3"  # defaults

def test_config_load_yaml(tmp_path):
    """测试加载YAML配置"""
    import yaml
    from modules.config import load_config

    config_data = {
        'api': {
            'groq': {
                'api_key': 'test-key',
                'model': 'whisper-large-v3'
            }
        }
    }

    config_file = tmp_path / "test_config.yaml"
    with open(config_file, 'w') as f:
        yaml.dump(config_data, f)

    config = load_config(str(config_file))
    assert config.groq.api_key == 'test-key'


def test_environment_check_script_runs():
    """测试环境检查脚本可以成功运行"""
    result = subprocess.run(
        [sys.executable, "-m", "scripts.check_environment", "check_environment.py"],
        capture_output=True,
        text=True,
        cwd=Path(__file__).parent.parent
    )
    # 脚本应该能运行（返回0表示所有依赖就绪，返回1表示部分缺失但脚本本身无错）
    assert result.returncode in [0, 1], f"Script failed: {result.stderr}"
    assert "Video to Transcript - 环境检查" in result.stdout or "Video to Transcript" in result.stdout


def test_environment_check_functions():
    """测试环境检查函数正常工作"""
    from scripts.check_environment import check_python_version, check_ffmpeg, check_yt_dlp, check_all
    ok, detail = check_python_version()
    assert ok is True or ok is False
    assert isinstance(detail, str)
    results = check_all()
    assert "python" in results
    assert "ffmpeg" in results
    assert "yt_dlp" in results


def test_readme_en_exists_and_has_content():
    """测试README_EN.md存在且有内容"""
    readme_path = Path(__file__).parent.parent / "README_EN.md"
    assert readme_path.exists(), "README_EN.md not found"
    content = readme_path.read_text(encoding="utf-8")
    assert len(content) > 100, "README_EN.md is too short"
    assert "Video to Transcript" in content or "video-to-transcript" in content.lower()


def test_all_phase2_modules_can_be_imported():
    """测试所有Phase 2模块都可以被导入"""
    # 测试主要模块导入
    from modules.config import Config, GroqConfig, MinimaxConfig, load_config, get_config
    from modules.url_parser import parse_url, VideoType
    from modules.downloader import download_media, extract_audio
    from modules.audio_proc import normalize_audio
    from modules.asr_engine import transcribe, Transcript, Segment
    from modules.text_proc import add_punctuation, split_paragraphs
    from modules.llm_refine import refine_transcript
    from modules.output_formatter import to_txt, to_srt, to_markdown, to_json

    # 测试脚本模块导入
    from scripts.check_environment import check_all, check_python_version, check_ffmpeg


def test_config_has_phase2_features():
    """测试配置类包含Phase 2功能"""
    from modules.config import ASREngineConfig, AudioConfig, OutputConfig, DownloadConfig
    config = ASREngineConfig()
    assert hasattr(config, "model")
    audio = AudioConfig()
    assert hasattr(audio, "sample_rate")
    output = OutputConfig()
    assert hasattr(output, "default_format")