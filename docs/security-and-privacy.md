# Security and Data Privacy

## Summary
CentsibleLLM runs on your computer. It has no server of its own, no telemetry and no account. It reaches Claude only through your installed Claude Code.

## What goes to Anthropic
| Path | Data sent |
|---|---|
| Lean call | Your question, up to 3 earlier turns, and your notes if you set `CENTSIBLE_CONTEXT` or install the Memory add-on |
| Full Claude Code | Your request, recent lean turns, and all that Claude Code reads to do the work |

Your Anthropic agreement controls how that data is kept and used.

## What stays on your computer
The usage log is `~/.centsible-llm/usage.jsonl`. It stores the time, path, model and cost of each question. It stores question text (first 200 characters) only for answers that you mark as bad. The folder is created for your user only.

Full mode sessions are saved by Claude Code in the usual way.

## Controls
- The lean call has no tools, no MCP servers, no slash commands and no Claude Code settings. It cannot read or change files. It does not save a session.
- Full mode starts in the `default` permission mode. You must choose to allow more.
- The notes command runs without a shell. It runs with your user rights, so use only a command that you trust.
- The tool uses only the Python standard library.

## Certifications
CentsibleLLM has no security certification, such as SOC 2 or ISO 27001, and has had no outside audit.

## Report a problem
Use "Report a vulnerability" on the GitHub Security tab. Do not open a public issue.
