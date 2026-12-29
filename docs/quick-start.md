# Quick Start and Install Guide

## Before you start
- A Mac or Linux computer. We tested on macOS only.
- Python 3.9 or later.
- [Claude Code](https://claude.com/claude-code), installed and signed in.
- Git, and an internet connection.

## Install
```
git clone https://github.com/chadlmc1970/centsible-llm
cd centsible-llm
./install.sh
```
The installer puts CentsibleLLM in its own environment. It links the command into `~/.local/bin`. It does not need admin rights.

If you use pipx: `pipx install git+https://github.com/chadlmc1970/centsible-llm`

## First run
1. Go to your project folder.
2. Type `centsible-llm`.
3. Ask a simple question, such as `what does git rebase do`. A lean call answers it.
4. Type `/stats` to see your share of lean answers and the cost.

## If the command is not found
Add `~/.local/bin` to your PATH, then open a new terminal.
