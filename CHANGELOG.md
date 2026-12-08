# Changelog

## 1.1.0 (unreleased)
- Fixed: `--title` is now used (it was ignored before).
- Fixed: a clear error message, instead of a traceback, when the system has no notification service.
- Added: argument validation, pinned `requirements.txt`, 15 tests, CI on Linux and Windows with a pip-audit scan.
- Changed: `pop up notifier.py` renamed to `notifier.py`, and the logic split into testable functions.
