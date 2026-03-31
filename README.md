# Claude Computer Use

A Python implementation of Claude's [computer use](https://docs.anthropic.com/en/docs/computer-use) capability. This agent uses Claude to interact with a computer desktop by taking screenshots, clicking, typing, and running commands.

## Prerequisites

- Python 3.10+
- Linux with X11 display server
- System packages: `scrot`, `xdotool`, `imagemagick`
- An [Anthropic API key](https://console.anthropic.com/)

### Install system dependencies (Ubuntu/Debian)

```bash
sudo apt-get install scrot xdotool imagemagick
```

## Setup

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY="your-api-key"
```

## Usage

### Command line

```bash
python -m computer_use.agent "Open Firefox and go to example.com"
```

### Options

```
python -m computer_use.agent --help

positional arguments:
  task                  The task for Claude to perform

options:
  --model MODEL         Model to use (default: claude-sonnet-4-6)
  --width WIDTH         Display width (default: 1024)
  --height HEIGHT       Display height (default: 768)
  --max-iterations N    Max iterations (default: 20)
```

### As a library

```python
from computer_use import run_agent

messages = run_agent(
    task="Take a screenshot and describe what you see",
    display_width=1920,
    display_height=1080,
)
```

## Architecture

- **`computer_use/agent.py`** - Agent loop that calls the Claude API and processes tool results
- **`computer_use/tools.py`** - Tool executor that performs actions on the local machine using `xdotool` and `scrot`

## Supported Actions

| Action | Description |
|--------|-------------|
| `screenshot` | Capture the current screen |
| `left_click` | Left-click at coordinates |
| `right_click` | Right-click at coordinates |
| `middle_click` | Middle-click at coordinates |
| `double_click` | Double-click at coordinates |
| `triple_click` | Triple-click at coordinates |
| `mouse_move` | Move cursor to coordinates |
| `type` | Type a string of text |
| `key` | Press a key or key combination (e.g., `ctrl+c`) |
| `scroll` | Scroll in a direction at coordinates |
| `left_click_drag` | Click and drag between two points |
| `wait` | Pause for a duration |

## Security Notice

Computer use gives Claude control over your machine. Always run in an isolated environment (VM or container) when possible. See [Anthropic's computer use documentation](https://docs.anthropic.com/en/docs/computer-use) for security best practices.
