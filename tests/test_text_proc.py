import pytest
from modules.text_proc import (
    add_punctuation,
    split_paragraphs,
    detect_language,
    clean_text
)

def test_add_punctuation_english():
    """测试英文标点修复"""
    text = "hello world this is a test"
    result = add_punctuation(text, "en")
    assert "." in result or "," in result

def test_split_paragraphs():
    """测试段落分割"""
    text = "First paragraph here. Second sentence. Third sentence."
    paragraphs = split_paragraphs(text)
    assert len(paragraphs) >= 1

def test_detect_language_english():
    """测试英语检测"""
    text = "Hello world this is a test"
    lang = detect_language(text)
    assert lang == "en"

def test_detect_language_chinese():
    """测试中文检测"""
    text = "你好世界这是一个测试"
    lang = detect_language(text)
    assert lang == "zh"

def test_clean_text():
    """测试文本清理"""
    text = "  Hello   world  "
    result = clean_text(text)
    assert result == "Hello world"
    assert "  " not in result

def test_detect_language_japanese():
    """测试日语检测"""
    text = "これは日本語のテキストです"
    lang = detect_language(text)
    assert lang == "ja"

def test_split_paragraphs_by_length():
    """测试按长度分割段落"""
    text = "A" * 500  # 500 chars
    paragraphs = split_paragraphs(text, max_length=200)
    assert len(paragraphs) > 1
