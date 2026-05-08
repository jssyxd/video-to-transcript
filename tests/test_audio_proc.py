import pytest
import os
from unittest.mock import patch, MagicMock
from modules.audio_proc import normalize_audio, detect_audio_language, AudioProcessError

def test_normalize_audio_success(tmp_path):
    """测试音频标准化成功"""
    input_audio = tmp_path / "input.wav"
    output_audio = tmp_path / "output.wav"

    input_audio.write_bytes(b"RIFF" + b"\x00" * 100)

    with patch('subprocess.run') as mock_run:
        mock_run.return_value = MagicMock(returncode=0)
        result = normalize_audio(str(input_audio), str(tmp_path))
        assert result.endswith('.wav')

def test_normalize_audio_ffmpeg_error(tmp_path):
    """测试FFmpeg错误"""
    input_audio = tmp_path / "input.wav"
    input_audio.write_bytes(b"RIFF" + b"\x00" * 100)

    with patch('subprocess.run') as mock_run:
        mock_run.return_value = MagicMock(returncode=1, stderr="ffmpeg error")
        with pytest.raises(AudioProcessError):
            normalize_audio(str(input_audio), str(tmp_path))

def test_detect_audio_language():
    """测试语种检测"""
    import modules.audio_proc as ap_module

    mock_model = MagicMock()
    mock_model.transcribe.return_value = {"language": "en"}

    with patch.object(ap_module, 'whisper') as mock_whisper:
        mock_whisper.load_model.return_value = mock_model
        lang = ap_module.detect_audio_language("dummy_path.wav")
        assert lang == "en"
