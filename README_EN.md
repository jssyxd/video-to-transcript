# Video to Transcript

Convert Twitter/YouTube video links into full transcripts for quick learning from educational videos (5-60 minutes).

## Features

- **Multi-platform Support**: YouTube, Twitter/X, local files
- **Speech Recognition**: Groq Whisper Large v3 (free and fast)
- **Local Backup**: Support for local Whisper models
- **LLM Refinement**: Optional Minimax API to optimize transcripts
- **Multiple Output Formats**: TXT, SRT, Markdown, JSON

## System Requirements

- Python 3.10+
- FFmpeg
- yt-dlp

## Installation

```bash
# Clone the project
cd video-to-transcript

# Install dependencies
pip install -r requirements.txt

# Install system dependencies (if not already installed)
# Ubuntu/Debian:
sudo apt install ffmpeg

# macOS:
brew install ffmpeg

# Windows:
# Download and install from https://ffmpeg.org/download.html
```

## Configuration

Edit `config.yaml` or set environment variables:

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
    - type: "groq"        # Primary Groq Whisper
      model: "whisper-large-v3"
    - type: "local"       # Fallback to local model
      model: "base"
```

Or set environment variables:

```bash
export GROQ_API_KEY="your-groq-api-key"
export MINIMAX_API_KEY="your-minimax-api-key"
```

## Usage

```bash
# Process YouTube video
python video2transcript.py "https://www.youtube.com/watch?v=..."

# Process Twitter/X video
python video2transcript.py "https://x.com/user/status/..."

# Process local file
python video2transcript.py "/path/to/video.mp4"

# Specify output format
python video2transcript.py "..." --format md

# Skip LLM refinement (faster)
python video2transcript.py "..." --no-llm

# Specify output directory
python video2transcript.py "..." --output ./my-output

# Specify language
python video2transcript.py "..." --lang zh
```

## Output Formats

| Format | Description | Use Case |
|--------|-------------|----------|
| `txt` | Plain text (default) | Quick reading, searching |
| `srt` | Subtitle format (with timestamps) | Video editing, translation |
| `md` | Markdown (with metadata) | Note-taking, sharing |
| `json` | Structured data | Programmatic processing |

## Project Structure

```
video-to-transcript/
├── config.yaml              # Configuration file
├── requirements.txt         # Python dependencies
├── video2transcript.py      # CLI main entry point
├── modules/
│   ├── url_parser.py        # URL parsing
│   ├── downloader.py        # Media download
│   ├── audio_proc.py       # Audio processing
│   ├── asr_engine.py        # Speech recognition
│   ├── text_proc.py        # Text processing
│   ├── llm_refine.py       # LLM refinement
│   ├── output_formatter.py  # Format output
│   └── config.py           # Configuration management
└── tests/                   # Test suite
```

## Development

```bash
# Run tests
pytest tests/ -v

# Run specific test
pytest tests/test_url_parser.py -v
```

## API Keys

- **Groq**: https://console.groq.com/keys (generous free tier)
- **Minimax**: https://platform.minimaxi.com/
