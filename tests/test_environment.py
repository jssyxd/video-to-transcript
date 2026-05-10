"""Tests for check_environment.py"""
import pytest
from scripts.check_environment import (
    check_python_version,
    check_ffmpeg,
    check_yt_dlp,
    is_windows,
    is_linux,
    is_macos,
    get_install_command,
)

def test_python_version():
    ok, detail = check_python_version()
    assert ok is True
    assert "Python" in detail

def test_install_command_linux():
    if is_linux():
        cmd = get_install_command("ffmpeg")
        assert "apt" in cmd or "dnf" in cmd

def test_install_command_windows():
    if is_windows():
        cmd = get_install_command("ffmpeg")
        assert "winget" in cmd or "ffmpeg.org" in cmd

def test_install_command_yt_dlp():
    cmd = get_install_command("yt-dlp")
    assert "pip" in cmd