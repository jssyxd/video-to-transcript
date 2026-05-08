"""Text Processor - 文本后处理"""
import re
from typing import List

def detect_language(text: str) -> str:
    """检测文本语言"""
    chinese_chars = len(re.findall(r'[一-鿿]', text))
    total_chars = len(text.replace(" ", ""))

    if total_chars == 0:
        return "en"

    chinese_ratio = chinese_chars / total_chars

    if chinese_ratio > 0.3:
        return "zh"

    japanese_chars = len(re.findall(r'[぀-ヿ]', text))
    if japanese_chars > total_chars * 0.2:
        return "ja"

    korean_chars = len(re.findall(r'[가-힯]', text))
    if korean_chars > total_chars * 0.2:
        return "ko"

    return "en"

def clean_text(text: str) -> str:
    """清理文本 - 去除多余空格和特殊字符"""
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f]', '', text)
    return text.strip()

def add_punctuation(text: str, language: str = "en") -> str:
    """添加/修复标点符号"""
    if language == "zh":
        text = re.sub(r'([一-鿿])([A-Za-z])', r'\1 \2', text)
        text = re.sub(r'([A-Za-z])([一-鿿])', r'\1 \2', text)

    text = clean_text(text)

    if not re.search(r'[。.!?]', text[-10:] if len(text) > 10 else text):
        if text and text[-1].isalnum():
            text += "."

    return text

def split_paragraphs(text: str, max_length: int = 400) -> List[str]:
    """将文本分割成段落"""
    if re.search(r'[。.!?]', text):
        sentences = re.split(r'(?<=[。.!?])\s+', text)
    else:
        sentences = [text[i:i+max_length] for i in range(0, len(text), max_length)]

    paragraphs = []
    current_paragraph = []
    current_length = 0

    for sentence in sentences:
        sentence = sentence.strip()
        if not sentence:
            continue

        if current_length + len(sentence) <= max_length:
            current_paragraph.append(sentence)
            current_length += len(sentence)
        else:
            if current_paragraph:
                paragraphs.append(" ".join(current_paragraph))
            current_paragraph = [sentence]
            current_length = len(sentence)

    if current_paragraph:
        paragraphs.append(" ".join(current_paragraph))

    return paragraphs if paragraphs else [text]

def format_timestamp(seconds: float) -> str:
    """将秒数转换为时间戳格式 HH:MM:SS"""
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"
