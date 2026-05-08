# Video to Transcript

将 Twitter/YouTube 视频链接转换为完整文字稿，方便快速学习课程类视频内容（5-60分钟）。

## 功能特性

- **多平台支持**: YouTube、Twitter/X、本地文件
- **语音识别**: Groq Whisper Large v3（免费快速）
- **本地备选**: 支持本地 Whisper 模型
- **LLM 精炼**: 可选 Minimax API 优化文字稿
- **多格式输出**: TXT、SRT、Markdown、JSON

## 系统要求

- Python 3.10+
- FFmpeg
- yt-dlp

## 安装

```bash
# 克隆项目
cd video-to-transcript

# 安装依赖
pip install -r requirements.txt

# 安装系统依赖 (如未安装)
# Ubuntu/Debian:
sudo apt install ffmpeg

# macOS:
brew install ffmpeg

# Windows:
# 从 https://ffmpeg.org/download.html 下载安装
```

## 配置

编辑 `config.yaml` 或设置环境变量：

```yaml
api:
  groq:
    api_key: "${GROQ_API_KEY}"
    model: "whisper-large-v3"
  minimax:
    api_key: "${MINIMAX_API_KEY}"
    base_url: "https://api.minimaxi.com/v1"
    model: "minimax-text-01"

asr:
  engines:
    - type: "groq"        # 首选 Groq Whisper
      model: "whisper-large-v3"
    - type: "local"       # 失败时使用本地模型
      model: "base"
```

或设置环境变量：

```bash
export GROQ_API_KEY="your-groq-api-key"
export MINIMAX_API_KEY="your-minimax-api-key"
```

## 使用方法

```bash
# 处理 YouTube 视频
python video2transcript.py "https://www.youtube.com/watch?v=..."

# 处理 Twitter/X 视频
python video2transcript.py "https://x.com/user/status/..."

# 处理本地文件
python video2transcript.py "/path/to/video.mp4"

# 指定输出格式
python video2transcript.py "..." --format md

# 跳过 LLM 精炼（更快）
python video2transcript.py "..." --no-llm

# 指定输出目录
python video2transcript.py "..." --output ./my-output

# 指定语言
python video2transcript.py "..." --lang zh
```

## 输出格式

| 格式 | 说明 | 适用场景 |
|------|------|----------|
| `txt` | 纯文本（默认） | 快速阅读、搜索 |
| `srt` | 字幕格式（带时间戳） | 视频编辑、翻译 |
| `md` | Markdown（含元数据） | 笔记、分享 |
| `json` | 结构化数据 | 程序处理 |

## 项目结构

```
video-to-transcript/
├── config.yaml              # 配置文件
├── requirements.txt         # Python 依赖
├── video2transcript.py      # CLI 主入口
├── modules/
│   ├── url_parser.py        # URL 解析
│   ├── downloader.py        # 媒体下载
│   ├── audio_proc.py       # 音频处理
│   ├── asr_engine.py        # 语音识别
│   ├── text_proc.py        # 文本处理
│   ├── llm_refine.py       # LLM 精炼
│   ├── output_formatter.py  # 格式输出
│   └── config.py           # 配置管理
└── tests/                   # 测试套件
```

## 开发

```bash
# 运行测试
pytest tests/ -v

# 运行特定测试
pytest tests/test_url_parser.py -v
```

## API 获取

- **Groq**: https://console.groq.com/keys（免费额度充足）
- **Minimax**: https://platform.minimaxi.com/