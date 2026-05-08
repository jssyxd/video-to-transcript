import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from modules.asr_engine import Transcript, Segment, GroqASR, LocalWhisperASR

def test_transcript_structure():
    """测试Transcript数据结构"""
    segment = Segment(start=0.0, end=1.0, text="Hello world")
    transcript = Transcript(
        segments=[segment],
        language="en",
        duration=1.0
    )
    assert len(transcript.segments) == 1
    assert transcript.segments[0].text == "Hello world"
    assert transcript.full_text() == "Hello world"

def test_groq_asr_init():
    """测试Groq ASR初始化"""
    engine = GroqASR(api_key="test_key", model="whisper-large-v3")
    assert engine.model == "whisper-large-v3"
    assert engine.base_url == "https://api.groq.com/openai/v1"

@pytest.mark.asyncio
async def test_groq_transcribe_success():
    """测试Groq转录成功"""
    engine = GroqASR(api_key="test_key")

    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "text": "Hello world",
        "language": "en",
        "duration": 1.0,
        "segments": [
            {"start": 0.0, "end": 1.0, "text": "Hello world"}
        ]
    }

    with patch('httpx.AsyncClient') as mock_client:
        mock_client.return_value.__aenter__.return_value.post = AsyncMock(return_value=mock_response)
        mock_client.return_value.__aexit__.return_value = None

        # Create a temp file for testing
        import tempfile
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as f:
            f.write(b"RIFF" + b"\x00" * 100)
            temp_path = f.name

        try:
            result = await engine.transcribe(temp_path)
            assert result.language == "en"
            assert len(result.segments) == 1
            assert result.segments[0].text == "Hello world"
        finally:
            import os
            os.unlink(temp_path)

def test_local_whisper_asr_init():
    """测试本地Whisper ASR初始化"""
    engine = LocalWhisperASR(model_size="base")
    assert engine.model_size == "base"
    assert engine._model is None  # Lazy loading

def test_create_asr_engine():
    """测试ASR引擎工厂函数"""
    from modules.asr_engine import create_asr_engine

    groq_engine = create_asr_engine("groq", api_key="test_key")
    assert isinstance(groq_engine, GroqASR)

    local_engine = create_asr_engine("local", model="base")
    assert isinstance(local_engine, LocalWhisperASR)