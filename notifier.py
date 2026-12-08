"""Cross-platform desktop reminder with friendly messages, repeating and snooze.

Usage examples:
  python notifier.py -m "Water the plants" --category plants --emoji
  python notifier.py -m "Stretch" -I 60                 # repeat every 60 minutes
  python notifier.py -m "Stand-up meeting" -t "Team"    # your own title
"""
from __future__ import annotations

import argparse
import logging
import random
import sys
import time
from pathlib import Path
from typing import Callable, Optional

EMOJIS = {"plants": "🌱", "health": "💪", "break": "☕", "default": "🔔"}
TEMPLATES = {
    "friendly": [("Hey{who}", "It's time: {msg}"), ("Friendly reminder{who}", "Don't forget: {msg}")],
    "cheerful": [("Good news{who}!", "{msg} — go do it 😄"), ("Heads up{who}!", "A quick reminder: {msg}")],
    "formal": [("Reminder{who}", "This is a reminder: {msg}"), ("Notice{who}", "Please attend to: {msg}")],
}


class NotifyError(RuntimeError):
    """The system notification service isn't available."""


def send_notification(title: str, message: str, app_icon: Optional[str] = None, timeout: int = 10) -> None:
    """Send a system notification using plyer."""
    try:
        from plyer import notification
        notification.notify(title=title, message=message, app_icon=app_icon, timeout=timeout)
    except ImportError as exc:
        raise NotifyError("plyer is not installed. Run: pip install -r requirements.txt") from exc
    except NotImplementedError as exc:
        raise NotifyError("No desktop notification service found on this system.") from exc


def compose(message: str, tone: str = "friendly", name: Optional[str] = None, category: str = "default",
            emoji: bool = False, title: Optional[str] = None, rng: random.Random | None = None) -> tuple[str, str]:
    """Build the (title, message) pair. An explicit title is used as-is; otherwise a template is picked."""
    who = f", {name}" if name else ""
    tpl_title, tpl_msg = (rng or random).choice(TEMPLATES.get(tone, TEMPLATES["friendly"]))
    composed_title = title if title else tpl_title.format(who=who)
    composed_msg = tpl_msg.format(msg=message)
    if emoji:
        composed_title = f"{EMOJIS.get(category, EMOJIS['default'])} {composed_title}"
    return composed_title, composed_msg


def run(args: argparse.Namespace, send: Callable = send_notification, sleep: Callable = time.sleep,
        wait_for_enter: Callable = input, rng: random.Random | None = None) -> int:
    """Send the reminder(s). Returns how many notifications were sent."""
    icon = None
    if args.icon:
        if Path(args.icon).exists():
            icon = str(args.icon)
        else:
            logging.warning("Icon path not found: %s (ignoring)", args.icon)

    def one() -> None:
        title, message = compose(args.message, args.tone, args.name, args.category, args.emoji, args.title, rng)
        logging.info("Sending notification: %s - %s", title, message)
        send(title, message, app_icon=icon, timeout=args.timeout)

    sent = 0
    if args.interval > 0:
        logging.info("Repeating every %.2f minutes%s", args.interval,
                     f", {args.count} times" if args.count else " until Ctrl+C")
        while True:
            one()
            sent += 1
            if args.count and sent >= args.count:
                break
            sleep(args.interval * 60)
        return sent

    one()
    sent = 1
    if args.snooze > 0:
        logging.info("Press Enter to snooze for %d minutes, or Ctrl+C to exit", args.snooze)
        wait_for_enter()
        sleep(args.snooze * 60)
        one()
        sent += 1
    return sent


def parse_args(argv=None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Desktop reminder notifications (plyer)")
    p.add_argument("-m", "--message", required=True, help="Notification message")
    p.add_argument("-t", "--title", default=None, help="Your own title (default: a friendly template)")
    p.add_argument("-n", "--name", default=None, help="Your name for personalization")
    p.add_argument("--tone", choices=tuple(TEMPLATES), default="friendly", help="Tone of the message")
    p.add_argument("--category", choices=tuple(EMOJIS), default="default", help="Category for the emoji")
    p.add_argument("--emoji", action="store_true", help="Include an emoji matching the category")
    p.add_argument("--snooze", type=int, default=0, help="If >0, press Enter to snooze for this many minutes")
    p.add_argument("-i", "--icon", default=None, help="Path to an icon file (.ico or .png)")
    p.add_argument("-o", "--timeout", type=int, default=10, help="Notification timeout in seconds")
    p.add_argument("-I", "--interval", type=float, default=0.0, help="Repeat interval in minutes (0 = once)")
    p.add_argument("-c", "--count", type=int, default=0, help="Times to repeat (0 = until stopped, with --interval)")
    args = p.parse_args(argv)
    if not args.message.strip():
        p.error("--message must not be empty")
    for opt in ("snooze", "count", "interval"):
        if getattr(args, opt) < 0:
            p.error(f"--{opt} must not be negative")
    if args.timeout <= 0:
        p.error("--timeout must be positive")
    return args


def main(argv=None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")
    args = parse_args(argv)
    try:
        run(args, send=send_notification)  # looked up at call time
    except NotifyError as exc:
        logging.error("%s", exc)
        return 1
    except KeyboardInterrupt:
        logging.info("Stopped by user")
    return 0


if __name__ == "__main__":
    sys.exit(main())
