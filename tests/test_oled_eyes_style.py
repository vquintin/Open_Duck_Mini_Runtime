"""Choosing an eye style must not make the walk loop wait for the SD card."""

import builtins
import threading
import time

import pytest

from mini_bdx_runtime import oled_eyes


@pytest.fixture
def style_file(tmp_path, monkeypatch):
    path = tmp_path / "style"
    monkeypatch.setattr(oled_eyes, "STYLE_FILE", str(path))

    def no_screen(*args):
        raise OSError("no screen")

    monkeypatch.setattr(oled_eyes, "Ssd1306", no_screen)
    return path


def test_slow_card_does_not_block_the_walk(style_file, monkeypatch):
    writing = threading.Event()
    release = threading.Event()
    real_open = builtins.open

    def slow_open(file, mode="r", *args, **kwargs):
        if str(file) == str(style_file) and "w" in mode:
            writing.set()
            release.wait(5)
        return real_open(file, mode, *args, **kwargs)

    monkeypatch.setattr(builtins, "open", slow_open)
    eyes = oled_eyes.OledEyes()
    try:
        start = time.monotonic()
        style = eyes.next_style()
        assert writing.wait(2)
        # The write is stuck: the walk's calls still return at once.
        eyes.update(False, (0.0, 0.0, 0.0, 0.0), 9.8)
        assert time.monotonic() - start < 1
        assert not style_file.exists()
    finally:
        release.set()
        eyes.stop()
    assert style_file.read_text().strip() == style


def test_last_choice_is_saved_on_stop(style_file):
    eyes = oled_eyes.OledEyes()
    eyes.next_style()
    last = eyes.next_style()
    eyes.stop()
    assert oled_eyes.load_style("robot") == last


def test_direct_style_is_not_saved(style_file):
    # The bring-up test sets eyes.style itself to leave the choice alone.
    eyes = oled_eyes.OledEyes()
    eyes.style = "pixel"
    eyes.stop()
    assert not style_file.exists()
