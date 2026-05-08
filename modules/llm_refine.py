"""LLM Refine - 使用LLM精炼文字稿"""
import os
import httpx
from typing import Optional
from .asr_engine import Transcript, Segment

class LLMError(Exception):
    """LLM调用异常"""
    pass

class MinimaxClient:
    """Minimax API客户端"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = "https://api.minimaxi.com/v1",
        model: str = "minimax-text-01"
    ):
        self.api_key = api_key or os.getenv("MINIMAX_API_KEY")
        self.base_url = base_url
        self.model = model

        if not self.api_key:
            raise ValueError("MINIMAX_API_KEY not set")

    async def chat(self, prompt: str, language: str = "zh") -> str:
        """调用Minimax聊天API"""
        system_prompt = f"""你是一个专业的文字稿编辑助手。
请优化以下文字稿，保持原意，改善可读性。
规则：
1. 修复语法错误
2. 添加适当的标点符号
3. 保持专业术语
4. 分段合理
语言：{'中文' if language == 'zh' else '英文'}"""

        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.3
                }
            )

            if response.status_code != 200:
                raise LLMError(f"Minimax API error: {response.status_code} - {response.text}")

            data = response.json()
            return data["choices"][0]["message"]["content"]

def get_refine_prompt(text: str, language: str = "zh") -> str:
    """生成精炼提示词"""
    return f"""请优化以下文字稿：

{text}

要求：
1. 保持原意，不要添加额外内容
2. 修复明显的语音识别错误
3. 改善句子连贯性
4. 添加适当的标点符号
5. 分段合理，每段约200-400字
6. 保留关键术语和人名
7. {'中文' if language == 'zh' else 'English'}输出"""

async def refine_transcript(
    transcript: Transcript,
    language: Optional[str] = None,
    use_llm: bool = True
) -> Transcript:
    """精炼文字稿"""
    if not use_llm:
        return transcript

    lang = language or transcript.language or detect_lang_from_text(transcript.full_text())
    full_text = transcript.full_text()

    from .text_proc import split_paragraphs
    paragraphs = split_paragraphs(full_text)

    refined_paragraphs = []
    client = MinimaxClient()

    for para in paragraphs:
        if len(para) < 10:
            refined_paragraphs.append(para)
            continue

        try:
            prompt = get_refine_prompt(para, lang)
            refined = await client.chat(prompt, lang)
            refined_paragraphs.append(refined)
        except Exception as e:
            refined_paragraphs.append(para)

    new_segments = []
    current_pos = 0

    for para in refined_paragraphs:
        start = current_pos
        end = current_pos + len(para)
        new_segments.append(Segment(start=start, end=end, text=para))
        current_pos = end + 2

    return Transcript(
        segments=new_segments,
        language=lang,
        duration=transcript.duration
    )

def detect_lang_from_text(text: str) -> str:
    """从文本检测语言"""
    from .text_proc import detect_language
    return detect_language(text)