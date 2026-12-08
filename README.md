# Notification Reminder

I wanted to be able to send myself a desktop reminder from the terminal. The first version was a single Python script using Plyer. I used AI to help clean up the script and add tests. [First version](https://github.com/asmithprabhav-commits/notification-reminder/blob/ea4a62c615d69b8aa0baff9feb15f9116716df30/pop%20up%20notifier.py)

The first version accepted `--title` and then always picked a template title. The script now uses the title you pass in, and there's a test for that. [Test](tests/test_notifier.py#L28)

## Run it

Use Python 3.10 or newer in a desktop session with notifications enabled.

```sh
python -m pip install -r requirements.txt
python notifier.py -m "Stand up and stretch" --title "Break"
```

Add `--interval 30 --count 4` to send four reminders at 30-minute intervals, starting now. If you omit `--count`, press Ctrl+C in the terminal to stop the reminders.

For a one-time reminder, add `--snooze 10` and press Enter in the terminal after the first notification to get it again in ten minutes. Run `python notifier.py --help` for the other options.

Sending notifications depends on the desktop's notification service. The script exits with a message if it can't send one.

## Tests

```sh
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

The tests swap in fake notification and sleep functions, so they can check repeats and snooze without waiting or showing popups. [Changelog](CHANGELOG.md)
