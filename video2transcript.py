"""Video to Transcript CLI - 主入口"""
import sys
import asyncio
import argparse
from pathlib import Path
from typing import Optional

from modules import (
    parse_url,
    VideoType,
    download_media,
    extract_audio,
    normalize_audio,
    transcribe,
    add_punctuation,
    split_paragraphs,
    refine_transcript,
    to_txt,
    to_srt,
    to_markdown,
    to_json,
    Transcript,
    Segment
)
from modules.config import load_config, get_config

async def process_video(
    url: str,
    output_dir: str = "./output",
    output_format: str = "txt",
    use_llm: bool = True,
    language: Optional[str] = None
) -> str:
    """处理单个视频"""
    print(f"Processing: {url}")
    
    video_type, _ = parse_url(url)
    print(f"  Detected type: {video_type.value}")
    
    config = get_config()
    download_dir = config.download.temp_dir
    Path(download_dir).mkdir(parents=True, exist_ok=True)
    
    print(f"  Downloading media...")
    video_path = await download_media(url, download_dir)
    print(f"  Downloaded to: {video_path}")
    
    print(f"  Extracting audio...")
    audio_path = await extract_audio(video_path, download_dir)
    print(f"  Audio extracted: {audio_path}")
    
    print(f"  Transcribing with Whisper...")
    transcript = await transcribe(audio_path, language)
    print(f"  Transcribed {len(transcript.segments)} segments, language: {transcript.language}")
    
    print(f"  Processing text...")
    full_text = transcript.full_text()
    full_text = add_punctuation(full_text, transcript.language)
    paragraphs = split_paragraphs(full_text)
    
    new_segments = []
    pos = 0
    for para in paragraphs:
        new_segments.append(Segment(start=pos, end=pos+1, text=para))
        pos += 2
    transcript = Transcript(
        segments=new_segments,
        language=transcript.language,
        duration=transcript.duration
    )
    
    if use_llm:
        print(f"  Refining with LLM...")
        try:
            transcript = await refine_transcript(transcript, language, use_llm=True)
        except Exception as e:
            print(f"  LLM refine failed, using raw transcript: {e}")
    
    print(f"  Generating {output_format} output...")
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    output_path = Path(output_dir) / f"transcript.{output_format}"
    
    if output_format == "txt":
        content = to_txt(transcript)
    elif output_format == "srt":
        content = to_srt(transcript)
    elif output_format == "md":
        content = to_markdown(transcript, title=f"Transcript - {url}")
    elif output_format == "json":
        content = to_json(transcript)
    else:
        content = to_txt(transcript)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"  Output saved to: {output_path}")
    return str(output_path)

def main():
    """CLI主函数"""
    parser = argparse.ArgumentParser(
        description="Video to Transcript - 将视频链接转换为文字稿",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  video2transcript "https://www.youtube.com/watch?v=..."
  video2transcript "https://twitter.com/user/status/..."
  video2transcript "/path/to/video.mp4"
  video2transcript "..." --output ./output --format md --no-llm
        """
    )
    
    parser.add_argument("url", help="视频URL或本地文件路径")
    parser.add_argument("--output", "-o", default="./output", help="输出目录 (default: ./output)")
    parser.add_argument("--format", "-f", default="txt",
                       choices=["txt", "srt", "md", "json"],
                       help="输出格式 (default: txt)")
    parser.add_argument("--no-llm", action="store_true", help="跳过LLM精炼")
    parser.add_argument("--lang", "-l", help="指定语言 (如 zh, en, ja)")
    parser.add_argument("--config", "-c", default="config.yaml", help="配置文件路径")
    
    args = parser.parse_args()
    
    config = load_config(args.config)
    
    try:
        result = asyncio.run(process_video(
            url=args.url,
            output_dir=args.output,
            output_format=args.format,
            use_llm=not args.no_llm,
            language=args.lang
        ))
        print(f"\nDone! Output: {result}")
        return 0
    except KeyboardInterrupt:
        print("\nInterrupted by user")
        return 130
    except Exception as e:
        print(f"\nError: {e}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())
