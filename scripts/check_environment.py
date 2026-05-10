"""Environment Check - 依赖检查和自动安装脚本"""
import os
import sys
import subprocess
import platform
from pathlib import Path

class Colors:
    GREEN = "\033[92m"
    RED = "\033[91m"
    YELLOW = "\033[93m"
    RESET = "\033[0m"

def is_windows() -> bool:
    return platform.system() == "Windows"

def is_linux() -> bool:
    return platform.system() == "Linux"

def is_macos() -> bool:
    return platform.system() == "Darwin"

def check_python_version() -> tuple[bool, str]:
    version = sys.version_info
    if version >= (3, 10):
        return True, f"Python {version.major}.{version.minor}.{version.micro}"
    return False, f"Python {version.major}.{version.minor} - 需要 3.10+"

def check_ffmpeg() -> tuple[bool, str]:
    try:
        result = subprocess.run(
            ["ffmpeg", "-version"],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            version_line = result.stdout.split("\n")[0]
            return True, version_line
    except FileNotFoundError:
        pass
    return False, "FFmpeg 未安装"

def check_yt_dlp() -> tuple[bool, str]:
    try:
        result = subprocess.run(
            ["yt-dlp", "--version"],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            return True, f"yt-dlp {result.stdout.strip()}"
    except FileNotFoundError:
        pass
    return False, "yt-dlp 未安装"

def check_whisper_model(model_size: str = "base") -> tuple[bool, str]:
    try:
        import whisper
        # Whisper models are cached at ~/.cache/whisper/
        # The model file is named like: base.pt, small.pt, medium.pt, large.pt
        model_file = Path.home() / ".cache" / "whisper" / f"{model_size}.pt"
        if model_file.exists():
            return True, f"Whisper model '{model_size}' cached"
        else:
            return False, f"Whisper model '{model_size}' not downloaded"
    except ImportError:
        return False, "Whisper 未安装"

def get_install_command(component: str) -> str:
    os_name = platform.system()
    if os_name == "Windows":
        if component == "ffmpeg":
            return "winget install ffmpeg  # 或从 https://ffmpeg.org/download.html 下载"
        elif component == "yt dlp":
            return "pip install yt-dlp"
        elif component == "python":
            return "从 https://python.org/downloads/ 下载 Python 3.10+"
    elif os_name == "Linux":
        if component == "ffmpeg":
            return "sudo apt install ffmpeg  # Debian/Ubuntu\nsudo dnf install ffmpeg  # Fedora"
        elif component == "yt dlp":
            return "pip install yt-dlp"
        elif component == "python":
            return "sudo apt install python3.10+  # 或使用 pyenv"
    elif os_name == "Darwin":
        if component == "ffmpeg":
            return "brew install ffmpeg"
        elif component == "yt dlp":
            return "pip install yt-dlp"
        elif component == "python":
            return "brew install python3.10+"
    return f"请手动安装 {component}"

def check_all() -> dict:
    return {
        "python": check_python_version(),
        "ffmpeg": check_ffmpeg(),
        "yt_dlp": check_yt_dlp(),
        "whisper": check_whisper_model("base"),
    }

def print_status(name: str, ok: bool, detail: str):
    status = f"{Colors.GREEN}✓{Colors.RESET}" if ok else f"{Colors.RED}✗{Colors.RESET}"
    print(f"  {status} {name}: {detail}")

def main():
    print("=" * 60)
    print("Video to Transcript - 环境检查")
    print("=" * 60)
    print()

    results = check_all()
    all_ok = True

    for name, (ok, detail) in results.items():
        print_status(name, ok, detail)
        if not ok:
            all_ok = False
            install_cmd = get_install_command(name.replace("_", " "))
            print(f"    {Colors.YELLOW}安装命令:{Colors.RESET} {install_cmd}")

    print()
    if all_ok:
        print(f"{Colors.GREEN}所有依赖已就绪!{Colors.RESET}")
        return 0
    else:
        print(f"{Colors.RED}部分依赖缺失，请先安装后再运行程序{Colors.RESET}")
        return 1

if __name__ == "__main__":
    sys.exit(main())