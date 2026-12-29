# Quick Start and Install Guide

## Before you start
- A Mac, Linux or Windows computer. Linux and Windows are beta.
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

On Windows, run this in PowerShell in place of `./install.sh`:
```
powershell -ExecutionPolicy Bypass -File install.ps1
```

If you use pipx: `pipx install git+https://github.com/chadlmc1970/centsible-llm`

## First run
1. Go to your project folder.
2. Type `centsible-llm`.
3. Ask a simple question, such as `what does git rebase do`. A lean call answers it.
4. Type `/stats` to see your share of lean answers and the cost.

## If the command is not found
Add `~/.local/bin` to your PATH, then open a new terminal.
