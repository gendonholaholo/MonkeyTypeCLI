# MonkeyTyper CLI

A small terminal typing test inspired by [Monkeytype](https://monkeytype.com/).

## What works

- Interactive menu (`monkeytyper-cli`)
- Typing tests in `time` or `words` mode
- English (`en`) and Indonesian (`id`) word lists
- WPM/accuracy summary after each test
- Session history (current run only)
- Monkeytype API commands for personal stats and leaderboards (requires ApeKey)

## Requirements

- Python 3.10+
- [uv](https://docs.astral.sh/uv/) (recommended)

## Install (run from anywhere with uv)

From a local clone:

```bash
git clone https://github.com/gendonholaholo/MonkeyTypeCLI.git
cd MonkeyTypeCLI
uv tool install .
```

Or install directly from Git (no clone needed):

```bash
uv tool install git+https://github.com/gendonholaholo/MonkeyTypeCLI.git
```

Then run it from any directory:

```bash
monkeytyper-cli
```

To update after changes: `uv tool install --force .` (or reinstall from Git). To remove: `uv tool uninstall monkeytyper-cli`.

> Fish users: no activation needed — `uv tool install` puts `monkeytyper-cli` on your PATH.

## Run from the repo (development)

```bash
uv sync
uv run monkeytyper-cli          # or: uv run python -m monkeytyper_cli
```

## Usage

```bash
# interactive menu
monkeytyper-cli

# direct commands
monkeytyper-cli start --mode time --duration 30 --language en
monkeytyper-cli start --mode words --length 25 --language id
monkeytyper-cli leaderboard --mode time --language en
monkeytyper-cli stats
```

Optional (for `stats`): copy `.env.example` to `.env` and set `MONKEYTYPE_APE_KEY`.

## pip fallback

```bash
python -m venv .venv
source .venv/bin/activate        # fish: source .venv/bin/activate.fish
pip install -e .
monkeytyper-cli
```

## Notes

- `stats` needs a valid Monkeytype ApeKey (`MONKEYTYPE_APE_KEY`).
- Leaderboard uses Monkeytype's public API with default mode values (`time_60` / `words_25`).
- Word lists are small local samples in `src/monkeytyper_cli/data/`; expand them to improve variety.
