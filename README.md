![CentsibleLLM: not every question needs the big model](assets/centsible-llm-social.png)

# CentsibleLLM: cut Claude Code token use and cost

![License: MIT](https://img.shields.io/badge/license-MIT-green) ![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue) ![Dependencies: none](https://img.shields.io/badge/dependencies-none-brightgreen)

Most questions do not need the whole agent. CentsibleLLM answers them with a small, tool-free Claude call, and sends real work to full Claude Code in the same window.

We ran 50 everyday questions through CentsibleLLM and through stock Claude Code, on the same model each time.

| Total for 50 questions | Stock Claude Code | CentsibleLLM | Saved |
|---|---|---|---|
| Input tokens | 1,636,705 | 937,699 | 43% |
| List price | $1.68 | $1.09 | 35% |
| Model time | 309 s | 223 s | 28% |

33 questions stayed lean. For those, the list price was $0.14 against $0.82. The other 17 needed full Claude Code.

One run on one Mac, as reported by the Claude CLI. Lean answers are also shorter. Run it yourself with `python3 bench/run.py`, or use `/stats` to measure your own work.

## Install

You need [Claude Code](https://claude.com/claude-code), signed in, and Python 3.9 or later.

```sh
git clone https://github.com/chadlmc1970/centsible-llm
cd centsible-llm
./install.sh
centsible-llm
```

On Windows (beta), run this in PowerShell in place of `./install.sh`:

```powershell
powershell -ExecutionPolicy Bypass -File install.ps1
```

Each change is tested on macOS, Linux and Windows with a stand-in for Claude. Real Claude sessions are tested on macOS only.

If you use pipx: `pipx install git+https://github.com/chadlmc1970/centsible-llm`

## How it works

1. Orders, go-aheads, judgment calls and long messages go straight to full Claude Code.
2. Other questions go to a lean call. It picks Haiku, Sonnet, Opus or Fable by the question.
3. If the lean model cannot answer, it says so and full Claude Code takes over.

## Commands

| Type | Result |
|---|---|
| `/full your request` | Use full Claude Code |
| `-` | Mark the last answer as bad |
| `/stats` | Questions, lean share, bad answers and cost for 7 days |
| `/exit` | Close |

## Settings

| Variable | Use |
|---|---|
| `CENTSIBLE_PERMISSION` | Permission mode for full Claude Code. `default` blocks actions that need approval. `acceptEdits` allows file edits. `auto` lets it act by itself. |
| `CENTSIBLE_CONTEXT` | Optional command that adds your own notes to lean questions. It gets `{"prompt": ...}` on stdin and prints text. |

## Privacy

No telemetry. The log stays in `~/.centsible-llm/usage.jsonl`. It stores question text only for answers you mark as bad.

## Guides

[Quick start](docs/quick-start.md) · [User guide](docs/user-guide.md) · [FAQ](docs/faq.md) · [Security and privacy](docs/security-and-privacy.md) · [Troubleshooting](docs/troubleshooting.md) · [Support and releases](docs/support-and-releases.md) · [Terms](docs/terms.md)

## Contributing

Issues and pull requests are welcome. The most useful report is a question that went to the wrong path.

## License

MIT. CentsibleLLM is an independent project. It is not made or endorsed by Anthropic.
