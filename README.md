# Codie

Codie is a local-first terminal learning app for developers. It combines coding
practice, AI-style interviews, spaced-repetition flashcards, and role-based
roadmaps in a keyboard-first Textual TUI.

## Install From Source

```sh
cd codie
pip install -e ".[dev]"
codie --seed
codie
```

## Termux Setup

```sh
pkg update
pkg install python git
pip install -e .
codie --seed
codie
```

Codie auto-detects narrow terminals. Under 90 columns it uses compact stacked
views intended for phone screens.

## BYOK Setup

Codie does not bundle API keys and does not require paid AI access. Local mock
mode works out of the box. To use external providers, set environment variables:

```sh
export CODIE_OPENAI_API_KEY="..."
export CODIE_ANTHROPIC_API_KEY="..."
export CODIE_GEMINI_API_KEY="..."
export CODIE_OPENROUTER_API_KEY="..."
```

Config is stored at `~/.config/codie/config.toml`. Data is stored at
`~/.local/share/codie/codie.db` unless overridden.

## Usage

```sh
codie --version
codie --seed
codie --reset-demo
codie
```

Keyboard shortcuts:

- `j` / `k`: move
- `enter`: select
- `tab`: next
- `r`: run code
- `a`: ask AI
- `n`: notes
- `q`: back
- `?`: help

## Safety

Practice code runs locally in a temporary Python file with a timeout. Codie never
uses `shell=True` for problem execution and does not run shell commands from
problem text. User code still runs on your machine, so review code before
running it.
