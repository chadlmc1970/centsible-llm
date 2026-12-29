# User Guide

## What it does
CentsibleLLM answers plain questions with a small Claude call that has no tools. It sends real work to full Claude Code in the same window.

## How a message is routed
| Message | Path |
|---|---|
| A short go-ahead, such as "yes" or "do it" | Full Claude Code |
| An order, such as "fix the failing test" | Full Claude Code |
| A judgment call, such as "should we use this" | Full Claude Code |
| A message longer than 400 characters | Full Claude Code |
| All other questions | Lean call first |

If the lean call does not have what it needs, it passes the question to full Claude Code. This includes questions about your folder or computer.

## Models
The lean call picks Haiku, Sonnet, Opus or Fable from the words and length of the question. Full mode uses Opus.

## Commands
| Type | Result |
|---|---|
| `/full your request` | Use full Claude Code |
| `-` | Mark the last answer as bad |
| `/stats` | Questions, lean share, bad answers and cost for 7 days |
| `/exit` | Close |

Press Ctrl+C to stop a question in progress. A pasted block stays one question.

## Permissions in full mode
Set `CENTSIBLE_PERMISSION` before you start.

| Value | Result |
|---|---|
| `default` | Blocks actions that need approval. This is the starting value. |
| `acceptEdits` | Allows file edits |
| `auto` | Lets Claude Code act by itself |

## Add your own notes
Set `CENTSIBLE_CONTEXT` to a command that prints notes. The command gets `{"prompt": ...}` on its input. CentsibleLLM adds its output to lean questions. The command has 30 seconds to answer.

## Memory add-on (coming, not available yet)
CentsibleLLM Memory is a paid add-on in development. It will run on your own computer: macOS, with Linux and Windows as a beta. It needs Python 3.12 or later and PostgreSQL 16 or 17. Planned price: $9 a month or $90 a year, with 1 week free.
