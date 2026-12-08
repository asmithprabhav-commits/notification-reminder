import random
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import notifier  # noqa: E402


class Recorder:
    def __init__(self):
        self.sent, self.slept = [], []

    def send(self, title, message, app_icon=None, timeout=10):
        self.sent.append((title, message, app_icon, timeout))

    def sleep(self, seconds):
        self.slept.append(seconds)


def go(argv, **kw):
    rec = Recorder()
    n = notifier.run(notifier.parse_args(argv), send=rec.send, sleep=rec.sleep, rng=random.Random(0), **kw)
    return n, rec


def test_custom_title_is_used():  # v1 ignored --title completely
    _, rec = go(["-m", "Stand-up", "-t", "Team"])
    assert rec.sent[0][0] == "Team"
    assert "Stand-up" in rec.sent[0][1]


def test_template_title_with_name_and_emoji():
    title, msg = notifier.compose("Water the plants", tone="formal", name="Asmi", category="plants", emoji=True,
                                  rng=random.Random(1))
    assert title.startswith("🌱 ") and title.endswith(", Asmi")
    assert "Water the plants" in msg


@pytest.mark.parametrize("tone", list(notifier.TEMPLATES))
def test_every_tone_produces_text(tone):
    title, msg = notifier.compose("Drink water", tone=tone, rng=random.Random(0))
    assert title and "Drink water" in msg


def test_single_notification():
    n, rec = go(["-m", "Stretch", "-o", "5"])
    assert n == 1 and rec.slept == [] and rec.sent[0][3] == 5


def test_repeat_with_count_sleeps_between():
    n, rec = go(["-m", "Stretch", "-I", "0.5", "-c", "3"])
    assert n == 3 and len(rec.sent) == 3
    assert rec.slept == [30.0, 30.0]  # no sleep after the last one


def test_snooze_waits_for_enter_then_resends():
    pressed = []
    n, rec = go(["-m", "Call mom", "--snooze", "10"], wait_for_enter=lambda: pressed.append(1))
    assert n == 2 and pressed == [1] and rec.slept == [600]


def test_missing_icon_is_ignored(tmp_path):
    _, rec = go(["-m", "x", "-i", str(tmp_path / "missing.png")])
    assert rec.sent[0][2] is None
    icon = tmp_path / "icon.png"
    icon.write_bytes(b"png")
    _, rec = go(["-m", "x", "-i", str(icon)])
    assert rec.sent[0][2] == str(icon)


@pytest.mark.parametrize("argv", [["-m", "  "], ["-m", "x", "-c", "-1"], ["-m", "x", "-I", "-5"],
                                  ["-m", "x", "-o", "0"], ["-m", "x", "--tone", "angry"]])
def test_invalid_arguments(argv):
    with pytest.raises(SystemExit):
        notifier.parse_args(argv)


def test_missing_notification_service_gives_clear_error(monkeypatch, caplog):
    def broken(*a, **k):
        raise notifier.NotifyError("No desktop notification service found on this system.")
    monkeypatch.setattr(notifier, "send_notification", broken)
    assert notifier.main(["-m", "hello"]) == 1
    assert "No desktop notification service" in caplog.text
