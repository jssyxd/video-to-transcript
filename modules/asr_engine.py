"""ASR Engine - 语音转文字引擎"""
import os
import asyncio
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional, List
import httpx

@dataclass
class Segment:
    """音频片段"""
    start: float
    end: float
    text: str

@dataclass
class Transcript:
    """完整文字稿"""
    segments: List[Segment] = field(default_factory=list)
    language: str = "en"
    duration: float = 0.0
    detected_language: Optional[str] = None

    def full_text(self) -> str:
        """获取完整文本"""
        return " ".join(s.text for s in self.segments)

class ASREngine(ABC):
    """ASR引擎基类"""

    @abstractmethod
    async def transcribe(self, audio_path: str, language: Optional[str] = None) -> Transcript:
        """转录音频文件"""
        pass

class GroqASR(ASREngine):
    """Groq Whisper API"""

    def __init__(self, api_key: str, model: str = "whisper-large-v3"):
        self.api_key = api_key or os.getenv("GROQ_API_KEY")
        self.model = model
        self.base_url = "https://api.groq.com/openai/v1"

    async def transcribe(self, audio_path: str, language: Optional[str] = None) -> Transcript:
        """使用Groq Whisper转录"""
        if not self.api_key:
            raise ValueError("GROQ_API_KEY not set")

        with open(audio_path, "rb") as f:
            audio_data = f.read()

        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{self.base_url}/audio/transcriptions",
                headers={
                    "Authorization": f"Bearer {self.api_key}"
                },
                files={
                    "file": ("audio.wav", audio_data, "audio/wav"),
                    "model": (None, self.model),
                    "response_format": (None, "verbose_json"),
                }
            )

            if response.status_code != 200:
                raise Exception(f"Groq API error: {response.status_code} - {response.text}")

            data = response.json()

            segments = []
            for item in data.get("segments", []):
                segments.append(Segment(
                    start=item.get("start", 0.0),
                    end=item.get("end", 0.0),
                    text=item.get("text", "").strip()
                ))

            return Transcript(
                segments=segments,
                language=data.get("language", "en"),
                duration=data.get("duration", 0.0)
            )

class LocalWhisperASR(ASREngine):
    """本地Whisper模型"""

    def __init__(self, model_size: str = "base"):
        self.model_size = model_size
        self._model = None

    def _get_model(self):
        """懒加载模型"""
        if self._model is None:
            import whisper
            self._model = whisper.load_model(self.model_size)
        return self._model

    def detect_language(self, audio_path: str) -> str:
        """检测音频语种 (使用Whisper langdetect task)

        Returns:
            语言代码如 'en', 'zh', 'ja', 'ko', etc.
        """
        model = self._get_model()
        try:
            result = model.transcribe(audio_path, task="langdetect")
            return result.get("language", "en")
        except Exception:
            return "en"

    async def transcribe(self, audio_path: str, language: Optional[str] = None) -> Transcript:
        """使用本地Whisper转录"""
        model = self._get_model()

        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None,
            lambda: model.transcribe(audio_path, language=language)
        )

        segments = []
        for seg in result.get("segments", []):
            segments.append(Segment(
                start=seg.get("start", 0.0),
                end=seg.get("end", 0.0),
                text=seg.get("text", "").strip()
            ))

        return Transcript(
            segments=segments,
            language=result.get("language", "en"),
            duration=result.get("duration", 0.0)
        )

def create_asr_engine(engine_type: str = "groq", **kwargs) -> ASREngine:
    """工厂函数创建ASR引擎"""
    if engine_type == "groq":
        return GroqASR(api_key=kwargs.get("api_key"))
    elif engine_type == "local":
        return LocalWhisperASR(model_size=kwargs.get("model", "base"))
    else:
        raise ValueError(f"Unknown ASR engine: {engine_type}")

async def transcribe(audio_path: str, language: Optional[str] = None) -> Transcript:
    """转录音频文件 (使用本地Whisper模型)"""
    engine = LocalWhisperASR(model_size="base")
    return await engine.transcribe(audio_path, language)