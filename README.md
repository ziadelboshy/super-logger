# Super Logger

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Dependency](https://img.shields.io/badge/watchdog-powered-1f6feb)](https://github.com/gorakhargosh/watchdog)

**Super Logger** is a small, dependable command-line utility for recording filesystem activity in real time. Point it at a directory and it will recursively capture file and folder creations, changes, deletions, and moves in a daily, timestamped log.

> Ideal for lightweight auditing, troubleshooting, and keeping an activity trail while working locally.

## Highlights

| Capability | Details |
| --- | --- |
| Real-time monitoring | Watches a directory tree recursively using [`watchdog`](https://github.com/gorakhargosh/watchdog). |
| Daily log files | Writes activity to `logs/YYYY-MM-DD.log` inside the directory being monitored. |
| Clear event records | Includes local time, event type, source path, and move destinations. |
| Loop prevention | Excludes changes in its own log-output directory so log writes do not trigger more logs. |
| Simple workflow | Supply a path on the command line or enter one when prompted. |

## Requirements

- Python 3.9 or later
- `pip`

## Installation

Clone the repository, enter it, and install the package:

```shell
git clone https://github.com/ziadelboshy/super-logger.git
cd super-logger
python -m pip install .
```

For local development, use an editable install instead:

```shell
python -m pip install -e .
```

## Usage

### Monitor a directory

```shell
super-logger "/path/to/folder"
```

Windows example:

```powershell
super-logger "C:\Users\YourName\Documents"
```

### Use interactive mode

Run the command without a path and enter the directory when prompted:

```shell
super-logger
```

Stop monitoring at any time with `Ctrl+C`.

## Log output

Super Logger creates a `logs` directory under the directory you choose. Each day receives its own log file, so a monitored folder might look like this:

```text
project/
├── notes.txt
└── logs/
    └── 2026-08-01.log
```

Example entries:

```text
10:41:03 AM - Created - Path: /path/to/folder/report.txt
10:41:10 AM - Modified - Path: /path/to/folder/report.txt
10:42:01 AM - Moved - Path: /path/to/folder/report.txt
10:42:01 AM - Moved from /path/to/folder/report.txt to /path/to/folder/archive/report.txt
10:42:20 AM - Directory Deleted - Path: /path/to/folder/archive
```

Events produced by the logger's own `logs` directory are intentionally excluded.

## Development

Run the unit tests from the project root after installing the package:

```shell
python -m unittest discover -s tests -v
```

Project layout:

```text
super-logger/
├── src/super_logger/    # Installable Python package
│   └── main.py          # Command-line entry point and event handler
├── tests/test_main.py   # Unit tests
├── pyproject.toml       # Package metadata and dependencies
├── LICENSE
└── README.md
```

## Contributing

Contributions are welcome. Please open an issue to discuss substantial changes, keep patches focused, and run the test suite before submitting a pull request.

## License

This project is licensed under the [MIT License](LICENSE).
