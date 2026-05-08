import pytest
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