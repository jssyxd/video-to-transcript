import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from modules.llm_refine import MinimaxClient, get_refine_prompt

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