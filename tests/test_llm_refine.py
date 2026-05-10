import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from modules.llm_refine import (
    MinimaxClient,
    DeepSeekClient,
    Proofreader,
    get_refine_prompt,
    _load_config
)

def test_minimax_client_init():
    """测试Minimax客户端初始化"""
    client = MinimaxClient(
        api_key="test_key",
        base_url="https://api.minimaxi.com/v1",
        model="minimax-text-01"
    )
    assert client.model == "minimax-text-01"
    assert client.base_url == "https://api.minimaxi.com/v1"

def test_minimax_client_no_api_key():
    """测试缺少API key时抛出异常"""
    with pytest.raises(ValueError) as exc_info:
        MinimaxClient(api_key="")
    assert "MINIMAX_API_KEY" in str(exc_info.value)

def test_refine_prompt_template():
    """测试Prompt模板"""
    prompt = get_refine_prompt("原始文本内容", "zh")
    assert "优化" in prompt
    assert "保留" in prompt
    assert "中文" in prompt

def test_refine_prompt_english():
    """测试英文Prompt"""
    prompt = get_refine_prompt("Original text content", "en")
    assert "English" in prompt

@pytest.mark.asyncio
async def test_minimax_client_chat():
    """测试Minimax聊天调用"""
    client = MinimaxClient(api_key="test_key")

    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "choices": [
            {"message": {"content": "优化后的文本"}}
        ]
    }

    with patch('httpx.AsyncClient') as mock_client:
        instance = AsyncMock()
        instance.post = AsyncMock(return_value=mock_response)
        instance.__aenter__ = AsyncMock(return_value=instance)
        instance.__aexit__ = AsyncMock(return_value=None)
        mock_client.return_value = instance

        result = await client.chat("你好世界", "zh")
        assert result == "优化后的文本"


# DeepSeekClient tests

def test_deepseek_client_init():
    """测试DeepSeek客户端初始化"""
    client = DeepSeekClient(
        api_key="test_key",
        base_url="https://api.deepseek.com/v1",
        model="deepseek-chat"
    )
    assert client.model == "deepseek-chat"
    assert client.base_url == "https://api.deepseek.com/v1"

def test_deepseek_client_no_api_key():
    """测试缺少API key时抛出异常"""
    with pytest.raises(ValueError) as exc_info:
        DeepSeekClient(api_key="")
    assert "DEEPSEEK_API_KEY" in str(exc_info.value)

@pytest.mark.asyncio
async def test_deepseek_client_chat():
    """测试DeepSeek聊天调用"""
    client = DeepSeekClient(api_key="test_key")

    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "choices": [
            {"message": {"content": "校对后的文本"}}
        ]
    }

    with patch('httpx.AsyncClient') as mock_client:
        instance = AsyncMock()
        instance.post = AsyncMock(return_value=mock_response)
        instance.__aenter__ = AsyncMock(return_value=instance)
        instance.__aexit__ = AsyncMock(return_value=None)
        mock_client.return_value = instance

        result = await client.chat("原始文本", "zh")
        assert result == "校对后的文本"


# Proofreader tests

def test_proofreader_init():
    """测试Proofreader初始化"""
    proofreader = Proofreader(
        batch_size=2000,
        model="deepseek-chat",
        api_provider="deepseek",
        deepseek_api_key="test_key"
    )
    assert proofreader.batch_size == 2000
    assert proofreader.model == "deepseek-chat"
    assert proofreader.api_provider == "deepseek"

def test_proofreader_count_tokens():
    """测试token计数"""
    proofreader = Proofreader(api_provider="deepseek", deepseek_api_key="test_key")

    # 中文文本
    chinese_text = "这是一段中文文本"
    tokens = proofreader._count_tokens(chinese_text)
    assert tokens > 0

    # 英文文本
    english_text = "This is an English text"
    tokens = proofreader._count_tokens(english_text)
    assert tokens > 0

def test_proofreader_split_into_sentences():
    """测试句子分割"""
    proofreader = Proofreader(api_provider="deepseek", deepseek_api_key="test_key")

    text = "第一句。第二句！第三句？"
    sentences = proofreader._split_into_sentences(text)
    assert len(sentences) == 3

def test_proofreader_split_into_batches():
    """测试批量分割"""
    proofreader = Proofreader(
        batch_size=10,
        api_provider="deepseek",
        deepseek_api_key="test_key"
    )

    # 创建足够长的文本以分割成多个批次
    text = "这是第一句。这是第二句。这是第三句。"
    batches = proofreader._split_into_batches(text)
    assert len(batches) > 0

@pytest.mark.asyncio
async def test_proofreader_proofread_batch():
    """测试单批次校对"""
    proofreader = Proofreader(api_provider="deepseek", deepseek_api_key="test_key")

    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "choices": [
            {"message": {"content": "校对后的文本"}}
        ]
    }

    with patch('httpx.AsyncClient') as mock_client:
        instance = AsyncMock()
        instance.post = AsyncMock(return_value=mock_response)
        instance.__aenter__ = AsyncMock(return_value=instance)
        instance.__aexit__ = AsyncMock(return_value=None)
        mock_client.return_value = instance

        result = await proofreader.proofread_batch("原始文本", "zh")
        assert result == "校对后的文本"

@pytest.mark.asyncio
async def test_proofreader_proofread_empty_transcript():
    """测试空文字稿处理"""
    from modules.asr_engine import Transcript, Segment

    proofreader = Proofreader(api_provider="deepseek", deepseek_api_key="test_key")

    transcript = Transcript(segments=[], language="zh", duration=0.0)
    result = await proofreader.proofread(transcript)

    assert len(result.segments) == 0

def test_proofreader_rebuild_segments():
    """测试segments重建"""
    from modules.asr_engine import Transcript, Segment

    proofreader = Proofreader(api_provider="deepseek", deepseek_api_key="test_key")

    original = Transcript(
        segments=[
            Segment(start=0.0, end=1.0, text="第一段"),
            Segment(start=1.0, end=2.0, text="第二段")
        ],
        language="zh",
        duration=2.0
    )

    refined_text = "第一段\n第二段"
    new_segments = proofreader._rebuild_segments(original, refined_text)

    assert len(new_segments) == 2
    assert all(isinstance(seg, Segment) for seg in new_segments)

def test_load_config():
    """测试配置加载"""
    config = _load_config()
    assert isinstance(config, dict)
