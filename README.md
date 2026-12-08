# Notification Reminder

A small Python command-line tool that pops up **desktop reminders** on Windows, macOS and Linux (via [plyer](https://github.com/kivy/plyer)). It writes friendly messages, can repeat on an interval, and has a snooze option.

## Install

```bash
pip install -r requirements.txt
```

## Usage

```bash
python notifier.py -m "Water the plants" --category plants --emoji
python notifier.py -m "Stretch" -I 60                      # every 60 minutes until Ctrl+C
python notifier.py -m "Drink water" -I 30 -c 4             # every 30 minutes, 4 times
python notifier.py -m "Stand-up meeting" -t "Team"         # your own title
python notifier.py -m "Call mom" --snooze 10               # press Enter to be reminded again in 10 minutes
python notifier.py -m "Submit report" -n Asmith --tone formal
```

| Option | Meaning |
|---|---|
| `-m, --message` | Reminder text (required) |
| `-t, --title` | Your own title (default: a friendly template) |
| `-n, --name` | Add your name to the title |
| `--tone` | `friendly`, `cheerful` or `formal` |
| `--category`, `--emoji` | Add an emoji: 🌱 plants, 💪 health, ☕ break, 🔔 default |
| `-I, --interval` / `-c, --count` | Repeat every N minutes, optionally a fixed number of times |
| `--snooze` | After the first reminder, press Enter to get it again in N minutes |
| `-i, --icon` / `-o, --timeout` | Icon file and how long the popup stays (seconds) |

If the system has no notification service (for example a server without a desktop), the tool exits with a clear message instead of a traceback.

## Testing

```bash
pip install -r requirements-dev.txt
pytest -v
```

The 15 tests cover:
- the custom title;
- templates, the name and emoji;
- every tone;
- single, repeated and counted reminders, including the sleep between them;
- the snooze flow;
- icon handling and argument validation;
- the error when no notification service exists.

Sending and sleeping are swapped for fakes, so the tests run instantly without real popups. CI runs them on Linux and Windows.

## Fixed in this version

- `--title` was accepted but ignored: the title always came from a template.
- `plyer` wasn't listed as a dependency. There's now a pinned `requirements.txt`.
- The script was renamed from `pop up notifier.py` (spaces in the name) to `notifier.py`.
