import pytest
import os
from unittest.mock import patch, MagicMock, AsyncMock
from modules.downloader import download_media, extract_audio, validate_url, DownloadError, FFmpegError

@pytest.fixture
def temp_dir(tmp_path):
    return str(tmp_path)

@pytest.mark.asyncio
async def test_download_youtube_success(temp_dir):
    """测试YouTube下载成功"""
    with patch('asyncio.create_subprocess_exec') as mock_subproc:
        mock_result = AsyncMock()
        mock_result.returncode = 0
        mock_result.communicate = AsyncMock(return_value=(b"", b""))
        mock_subproc.return_value = mock_result

        # Mock os.path.exists to return True for the output file
        with patch('os.path.exists', return_value=True):
            result = await download_media(
                "https://www.youtube.com/watch?v=test",
                temp_dir
            )
            assert result.endswith('.mp4')

@pytest.mark.asyncio
async def test_download_youtube_failure():
    """测试YouTube下载失败"""
    with patch('asyncio.create_subprocess_exec') as mock_subproc:
        mock_result = AsyncMock()
        mock_result.returncode = 1
        mock_result.communicate = AsyncMock(return_value=(b"", b"download failed"))
        mock_subproc.return_value = mock_result

        with pytest.raises(DownloadError):
            await download_media("https://www.youtube.com/watch?v=invalid", "/tmp")

@pytest.mark.asyncio
async def test_extract_audio_from_video(temp_dir):
    """测试从视频提取音频"""
    video_path = os.path.join(temp_dir, "test.mp4")
    with open(video_path, 'w') as f:
        f.write("mock video")

    with patch('asyncio.create_subprocess_exec') as mock_subproc:
        mock_result = AsyncMock()
        mock_result.returncode = 0
        mock_result.communicate = AsyncMock(return_value=(b"", b""))
        mock_subproc.return_value = mock_result

        with patch('os.path.exists', return_value=True):
            audio_path = await extract_audio(video_path, temp_dir)
            assert audio_path.endswith('.wav')

def test_validate_url():
    """测试URL验证"""
    from modules.downloader import validate_url
    assert validate_url("https://www.youtube.com/watch?v=test") == True
    assert validate_url("https://x.com/user/status/123") == True
    assert validate_url("invalid_url") == False