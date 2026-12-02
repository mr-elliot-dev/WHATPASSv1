# WHATPASS v2.0

**Modern CUPP-style CLI** — a local password-security lab utility with Rich terminal UI.

Programmed by Elliot.

## Safety model

WHATPASS supports synthetic lab tokens, local test-wordlist inspection, password-strength estimation and local policy auditing. It does not profile real people, collect personal identifiers, use leaked credential databases, attempt logins, or connect to remote services. Use only data you own or are explicitly authorized to assess. Avoid entering real account passwords.

## Features

- CUPP-style command-line switches (`-i`, `-w`, `-l`, `-a`, `-v`)
- Rich terminal banner, panels, tables and progress indicator
- Questionary interactive menu
- Synthetic test candidate generation with case, suffix, separator and leetspeak variants
- Local wordlist inspection and duplicate cleanup
- Password entropy estimate, strength and pattern analysis
- Password policy audit for local synthetic test files
- TXT, CSV and JSON report export
- SQLAlchemy / SQLite local activity history
- Pytest unit tests

## Install

### Kali Linux
```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Windows 11 PowerShell
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Usage

```bash
python main.py --help
python main.py -v
python main.py -i
python main.py -w reports/synthetic_wordlist.txt
python main.py -l
python main.py -a tests/sample_passwords.txt
python main.py
```

- `-i`: interactive synthetic lab profile builder
- `-w FILE`: inspect a local test wordlist and optionally save a cleaned copy
- `-l`: show built-in synthetic dataset templates (offline)
- `-a FILE`: audit a newline-separated local synthetic password test file
- `-v`: print version

The switches are inspired by CUPP's CLI convention; WHATPASS's behavior is independently implemented and intentionally does not reproduce real-person profiling or credential-targeting modes.

## Tests

```bash
pytest -v
```

## Layout

- `core/`: entropy, analysis and synthetic generator
- `modules/`: wordlist, audit and history functions
- `interface/`: Rich banner and menu
- `database/`: SQLAlchemy SQLite model
- `reports/`: report exporter and generated output
- `tests/`: automated tests
- `docs/`: security guidance
