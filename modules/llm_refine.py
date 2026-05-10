"""LLM Refine - 使用LLM精炼文字稿"""
import os
import re
import yaml
import httpx
from abc import ABC, abstractmethod
from typing import Optional, List, Tuple
from .asr_engine import Transcript, Segment

class LLMError(Exception):
    """LLM调用异常"""
    pass

class BaseLLMClient(ABC):
    """LLM客户端基类"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = "",
        model: str = ""
    ):
        self.api_key = api_key
        self.base_url = base_url
        self.model = model

    @abstractmethod
    async def chat(self, prompt: str, language: str = "zh") -> str:
        """调用LLM聊天API"""
        pass

    def _post_request(self, system_prompt: str, prompt: str, language: str) -> str:
        """通用的HTTP请求逻辑"""
        system_msg = system_prompt.format(
            language='中文' if language == 'zh' else 'English'
        )

        import asyncio
        async def _make_request():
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
                            {"role": "system", "content": system_msg},
                            {"role": "user", "content": prompt}
                        ],
                        "temperature": 0.3
                    }
                )

                if response.status_code != 200:
                    provider = self.__class__.__name__
                    raise LLMError(f"{provider} API error: {response.status_code} - {response.text}")

                data = response.json()
                return data["choices"][0]["message"]["content"]

        # 同步调用异步函数
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # 如果已经在运行中，创建一个新的协程
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(asyncio.run, _make_request())
                return future.result()
        else:
            return asyncio.run(_make_request())

    def _get_system_prompt(self, language: str) -> str:
        """获取系统提示词"""
        return """你是一个专业的文字稿编辑助手。
请优化以下文字稿，保持原意，改善可读性。
规则：
1. 修复语法错误
2. 添加适当的标点符号
3. 保持专业术语
4. 分段合理
语言：{language}"""


class MinimaxClient(BaseLLMClient):
    """Minimax API客户端"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = "https://api.minimaxi.com/v1",
        model: str = "minimax-text-01"
    ):
        super().__init__(
            api_key=api_key or os.getenv("MINIMAX_API_KEY"),
            base_url=base_url,
            model=model
        )

        if not self.api_key:
            raise ValueError("MINIMAX_API_KEY not set")

    async def chat(self, prompt: str, language: str = "zh") -> str:
        """调用Minimax聊天API"""
        system_prompt = self._get_system_prompt(language)
        return self._post_request(system_prompt, prompt, language)


class DeepSeekClient(BaseLLMClient):
    """DeepSeek API客户端 - 作为Minimax的备选"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = "https://api.deepseek.com/v1",
        model: str = "deepseek-chat"
    ):
        super().__init__(
            api_key=api_key or os.getenv("DEEPSEEK_API_KEY"),
            base_url=base_url,
            model=model
        )

        if not self.api_key:
            raise ValueError("DEEPSEEK_API_KEY not set")

    async def chat(self, prompt: str, language: str = "zh") -> str:
        """调用DeepSeek聊天API"""
        system_prompt = self._get_system_prompt(language)
        return self._post_request(system_prompt, prompt, language)


class Proofreader:
    """上下文感知的校对器 - 批量处理文字稿"""

    def __init__(
        self,
        batch_size: int = 2000,
        model: str = "deepseek-chat",
        api_provider: str = "deepseek",
        deepseek_api_key: Optional[str] = None,
        deepseek_base_url: str = "https://api.deepseek.com/v1",
        minimax_api_key: Optional[str] = None,
        minimax_base_url: str = "https://api.minimaxi.com/v1"
    ):
        self.batch_size = batch_size
        self.model = model
        self.api_provider = api_provider

        # Initialize the appropriate client
        if api_provider == "deepseek":
            self.client = DeepSeekClient(
                api_key=deepseek_api_key,
                base_url=deepseek_base_url,
                model=model
            )
        else:
            self.client = MinimaxClient(
                api_key=minimax_api_key,
                base_url=minimax_base_url,
                model=model
            )

    def _count_tokens(self, text: str) -> int:
        """估算文本token数量（中文约1.5 tokens/字符，英文约4 chars/token）"""
        chinese_chars = len(re.findall(r'[一-鿿]', text))
        other_chars = len(text) - chinese_chars
        return int(chinese_chars * 1.5 + other_chars / 4)

    def _split_into_batches(self, text: str) -> List[Tuple[str, int, int]]:
        """将文本分割成批量，每批约batch_size tokens"""
        batches = []
        sentences = self._split_into_sentences(text)

        current_batch = []
        current_tokens = 0

        for sentence in sentences:
            sentence_tokens = self._count_tokens(sentence)

            if current_tokens + sentence_tokens > self.batch_size and current_batch:
                # 完成当前批次
                batch_text = "".join(current_batch)
                start_idx = text.index(batch_text)
                batches.append((batch_text, start_idx, start_idx + len(batch_text)))
                current_batch = []
                current_tokens = 0

            current_batch.append(sentence)
            current_tokens += sentence_tokens

        # 处理最后一个批次
        if current_batch:
            batch_text = "".join(current_batch)
            start_idx = text.index(batch_text)
            batches.append((batch_text, start_idx, start_idx + len(batch_text)))

        return batches

    def _split_into_sentences(self, text: str) -> List[str]:
        """将文本分割成句子"""
        # 中英文句子分割
        sentences = re.split(r'(?<=[。！？.!?])\s*', text)
        return [s for s in sentences if s.strip()]

    def _create_proofread_prompt(self, text: str, language: str = "zh") -> str:
        """创建校对提示词"""
        return f"""请仔细校对以下文字稿，进行上下文感知的纠错和润色：

{text}

校对要求：
1. 修正明显的语音识别错误（如同音字错误、重复字词）
2. 根据上下文修正语义错误
3. 添加适当的标点符号
4. 改善句子连贯性和可读性
5. 保持原文的风格和语气
6. 保留关键术语、人名、地名等专有名词
7. 不要添加原文没有的内容
8. {'中文' if language == 'zh' else '英文'}输出

请直接返回校对后的文本，不需要解释。"""

    async def proofread_batch(self, text: str, language: str = "zh") -> str:
        """校对单个批次"""
        prompt = self._create_proofread_prompt(text, language)
        return await self.client.chat(prompt, language)

    async def proofread(self, transcript: Transcript) -> Transcript:
        """批量校对整个文字稿"""
        full_text = transcript.full_text()
        if not full_text.strip():
            return transcript

        language = transcript.language or "zh"

        # 分割成批次
        batches = self._split_into_batches(full_text)

        # 处理每个批次
        refined_parts = []
        for batch_text, start_idx, end_idx in batches:
            try:
                refined = await self.proofread_batch(batch_text, language)
                refined_parts.append((start_idx, refined))
            except Exception as e:
                # 如果校对失败，保留原文本
                refined_parts.append((start_idx, batch_text))

        # 按位置重新组装文本
        refined_parts.sort(key=lambda x: x[0])
        refined_text = "".join(part[1] for part in refined_parts)

        # 重建segments，保持原始timestamps
        new_segments = self._rebuild_segments(transcript, refined_text)

        return Transcript(
            segments=new_segments,
            language=language,
            duration=transcript.duration
        )

    def _rebuild_segments(self, original: Transcript, refined_text: str) -> List[Segment]:
        """重建segments，保持原始结构"""
        original_segments = original.segments

        # 如果没有原始segments，返回单个segment
        if not original_segments:
            return [Segment(start=0, end=len(refined_text), text=refined_text)]

        # 计算原始segments总长度
        total_original_len = sum(len(s.text) for s in original_segments)
        if total_original_len == 0:
            return [Segment(start=0, end=len(refined_text), text=refined_text)]

        # 按原始segment数量比例重建
        avg_segment_len = len(refined_text) / len(original_segments)
        new_segments = []
        for i, seg in enumerate(original_segments):
            start = int(i * avg_segment_len)
            end = int((i + 1) * avg_segment_len) if i < len(original_segments) - 1 else len(refined_text)
            new_segments.append(Segment(
                start=seg.start,  # 保持原始时间戳
                end=seg.end,
                text=refined_text[start:end]
            ))
        return new_segments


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

def _load_config() -> dict:
    """加载配置文件"""
    config_path = os.path.join(os.path.dirname(__file__), "..", "config.yaml")
    if os.path.exists(config_path):
        with open(config_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    return {}

async def refine_transcript(
    transcript: Transcript,
    language: Optional[str] = None,
    use_llm: bool = True,
    use_proofreading: bool = True
) -> Transcript:
    """精炼文字稿"""
    if not use_llm:
        return transcript

    lang = language or transcript.language or detect_lang_from_text(transcript.full_text())

    # 优先使用校对功能
    if use_proofreading:
        config = _load_config()
        proofreading_config = config.get("proofreading", {})

        if proofreading_config.get("enabled", True):
            try:
                proofreader = Proofreader(
                    batch_size=proofreading_config.get("batch_size", 2000),
                    model=proofreading_config.get("model", "deepseek-chat"),
                    api_provider=proofreading_config.get("api_provider", "deepseek"),
                    deepseek_api_key=os.getenv("DEEPSEEK_API_KEY"),
                    deepseek_base_url=proofreading_config.get("deepseek", {}).get("base_url", "https://api.deepseek.com/v1"),
                    minimax_api_key=os.getenv("MINIMAX_API_KEY"),
                    minimax_base_url=proofreading_config.get("minimax", {}).get("base_url", "https://api.minimaxi.com/v1")
                )
                return await proofreader.proofread(transcript)
            except Exception as e:
                # 如果校对失败，fallback到原来的逐段处理
                pass

    # Fallback: 原来的逐段处理方式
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