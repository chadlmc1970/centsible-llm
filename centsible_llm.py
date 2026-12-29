#!/usr/bin/env python3
"""CentsibleLLM: answers plain questions with a stripped-down Claude call and hands real work to full Claude Code."""
import json, math, os, re, select, shlex, shutil, subprocess, sys, textwrap, threading, time, uuid

try:
    import readline  # noqa: F401  (arrow keys and line editing at the prompt)
except ImportError:
    pass

WINDOWS = sys.platform == "win32"
if WINDOWS:
    import msvcrt

CLAUDE = shutil.which("claude") or os.path.expanduser("~/.local/bin/claude")
def memory_hook():
    """The CentsibleLLM Memory add-on, when it is installed."""
    base = os.path.expanduser("~/.local/share/centsible-memory")
    python = ("Scripts", "python.exe") if WINDOWS else ("bin", "python")
    command = [os.path.join(base, "venv", *python), os.path.join(base, "app", "hooks", "memory_hook.py"), "prompt"]
    return shlex.join(command) if all(os.path.exists(p) for p in command[:2]) else ""


CONTEXT = os.environ.get("CENTSIBLE_CONTEXT", memory_hook())  # command that prints notes for a question
PERMISSION = os.environ.get("CENTSIBLE_PERMISSION", "default")
HERE = os.path.expanduser("~/.centsible-llm")
LOG = os.path.join(HERE, "usage.jsonl")
HAIKU, SONNET, OPUS, FABLE = "claude-haiku-5-5", "claude-sonnet-5-6", "claude-opus-5-6", "claude-fable-5-2"
PASS = "NEED_FULL"
LEAN = ["--tools", "", "--strict-mcp-config", "--disable-slash-commands", "--setting-sources", ""]
SYSTEM = f"""You answer the user's questions with no tools or files. You cannot see any folder, project or computer, so any question about this folder, this project or this machine needs full Claude. Notes from a memory system may come with the question. They are notes and can be old.
Orders and go-aheads go to full Claude by rule; everything else comes to you first.
Reply with exactly {PASS} when a correct answer needs something you do not have, when the message wants something done or changed, even as a hint ("it is freezing in here"), or when it asks what is happening now or whether something was done.
Never reply {PASS} to thanks, chit-chat such as "ok cool", a question about you or about what was said, or general knowledge. Answer those yourself, and anything the records or this chat already hold.
Bracket notes in the earlier answers say which mode gave them. Use them if asked; never write them yourself.
Otherwise answer in one to three short plain sentences, simple words, active voice. No em dashes, no offers."""

HARD = re.compile(r"\b(prove|proof|derive|architect\w*|design|trade-?offs?|strategy|think hard|use fable)\b", re.I)
ABOUT_ME = re.compile(r"\b(i|my|me|our|we)\b", re.I)
FACT = re.compile(r"^(who|when|where|what('s| is| are| was)|how (many|much|far|long))\b", re.I)
EXPLAIN = re.compile(r"^(explain|why|how|define|summari[sz]e|what does)\b", re.I)
# Real work goes straight to full Claude. Everything else is a question a lean model tries first.
GO = re.compile(r"""^(go|yes|yep|yeah|yup|ok|okay|sure|do|send|ship|approved?|proceed|continue|finish|stop|wait|again|no|nope)([ ,]+(go|ahead|and|do|it|that|them|this|for|please|then|now|both|all|yes|send|ship))*[ .!?]*$|^[?!]+$""", re.I)
ORDER = re.compile(r"""^(?:(?:hey|ok|okay|also|and|now|then|so)[,:]? +)*(?:(?:please|can you|could you|will you|would you|can we|let'?s|i need you to|i want you to|we need to) +)?(?:please +)?(?:build|rebuild|fix|make|create|run|send|install|edit|change|update|add|delete|remove|deploy|restart|commit|push|test|open|check|find|show|read|look|search|get|pull|put|move|post|text|email|call|book|schedule|order|pay|buy|remind|remember|turn|set|dim|brighten|play|pause|skip|lock|unlock|research|review|analy[sz]e|compare|plan|download|save|cancel|reply|forward|submit|try|connect|rename|copy|clean|figure out|troubleshoot|audit|investigate|prepare|generate|record|publish|merge|log|implement|refactor|debug|configure)\b|^/full\b""", re.I)
ASKING = re.compile(r"""^(can you \w+ (emails|things|files|images|pdfs|pictures|texts|websites)\b[\w ]*\?$|open source|add \d|remind me (what|who|where|when|how|why|of|which)|show me how|run me through|call me \w+|find (the |a )?(derivative|integral|word|synonym|bug:)|check (my|this) (grammar|spelling)|turn (this|that) into (a |an )?[\w ]{0,20}(sentence|line|question|list)|(make|keep) (that|this|it|your)[\w ]{0,20}(shorter|simpler|longer)|(send|give|write) me (a|an|some) (one-?liner|line|sentence|example|joke|idea)|\w+ (vs\.?|or|of) |\w+ (recommendations?|engines?|question:))""", re.I)
JUDGMENT = re.compile(r"""\bshould (i|we)\b|\bwhat do you think\b|\b(recommend|advice|advise)\w*|\bworth it\b|\bgood idea\b|\bpros and cons\b|\bwhich (one|is better)\b|\bpriorit\w+|\bhelp (me|us) decide\b|\b(think hard|ultrathink|use opus|go deep|be thorough)\b""", re.I)


TTY = sys.stdout.isatty()


def paint(code, text):
    return f"\033[{code}m{text}\033[0m" if TTY else text


def dim(text):
    return paint("38;5;245", text)


def orange(text):
    return paint("38;5;173", text)


def width():
    return shutil.get_terminal_size((80, 24)).columns


def say(text, dot="⏺"):
    """An answer the way Claude Code shows it: a dot, then the text indented under it."""
    out, code = [], False
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            code = not code
            continue
        if code or line.lstrip().startswith("|"):
            out.append(line)
            continue
        lead = re.match(r"\s*([-*] |\d+\. )?", line).group(0)
        out += textwrap.wrap(line, max(20, width() - 3), subsequent_indent=" " * len(lead), break_long_words=False) or [""]
    body = "\n  ".join(out)
    body = re.sub(r"\*\*(.+?)\*\*", lambda m: paint("1", m.group(1)), body)
    body = re.sub(r"`([^`\n]+)`", lambda m: paint("38;5;111", m.group(1)), body)
    print(f"\n{dot} {body}")


class Spinner:
    FRAMES = "·✢✳✶✻✽✻✶✳✢"

    def __init__(self, word):
        self.word = word

    def __enter__(self):
        self.done = threading.Event()
        self.thread = threading.Thread(target=self.spin, daemon=True)
        if TTY:
            print()
            self.thread.start()
        return self

    def spin(self):
        start, i = time.time(), 0
        while not self.done.is_set():
            sys.stdout.write(f"\r\033[K{orange(self.FRAMES[i % len(self.FRAMES)] + ' ' + self.word + '…')} {dim(f'({int(time.time() - start)}s · ctrl+c to interrupt)')}")
            sys.stdout.flush()
            i += 1
            self.done.wait(0.12)

    def __exit__(self, *exc):
        self.done.set()
        if TTY and self.thread.is_alive():
            self.thread.join()
            sys.stdout.write("\r\033[K\033[1A")
            sys.stdout.flush()


def banner():
    lines = [("✻ Welcome to CentsibleLLM!", "1"), ("", "0"), ("  /full for full Claude, /exit to close", "38;5;245"), ("  - marks a bad answer, /stats shows the week", "38;5;245"), ("", "0"), ("  cwd: " + os.getcwd(), "38;5;245")]
    inner = max(len(t) for t, _ in lines) + 2
    print(orange("╭" + "─" * inner + "╮"))
    for text, code in lines:
        print(orange("│") + " " + paint(code, text.ljust(inner - 2)) + " " + orange("│"))
    print(orange("╰" + "─" * inner + "╯"))


def real_work(q):
    if len(q) <= 40 and GO.search(q):
        return True
    if JUDGMENT.search(q):
        return True
    return bool(ORDER.search(q) and not ASKING.search(q)) or len(q) > 400


def pick(q):
    if HARD.search(q) or len(q) > 600:
        return FABLE
    if ABOUT_ME.search(q) or len(q) > 200:
        return OPUS
    if FACT.match(q) and len(q) <= 90:
        return HAIKU
    if EXPLAIN.match(q):
        return SONNET
    return OPUS


def system_file():
    """The system prompt goes in a file: its quotes and line breaks do not survive a Windows command script."""
    path = os.path.join(HERE, "system.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(SYSTEM)
    return path


def records(q):
    """Runs CENTSIBLE_CONTEXT. It gets {"prompt": question} on stdin and prints plain text or Claude Code hook JSON."""
    if not CONTEXT:
        return ""
    try:
        out = subprocess.run(shlex.split(CONTEXT), capture_output=True, text=True, encoding="utf-8", timeout=30,
                             input=json.dumps({"prompt": q, "session_id": str(uuid.uuid4()), "hook_event_name": "UserPromptSubmit", "cwd": os.getcwd()})).stdout.strip()
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return ""
    try:
        return json.loads(out)["hookSpecificOutput"]["additionalContext"]
    except (ValueError, KeyError, TypeError):
        return out


def lean(q, past):
    model = pick(q)
    found = records(q)
    prompt = (f"Records:\n{found}\n\n" if found else "") + past + f"Question: {q}"
    start = time.time()
    done = subprocess.run([CLAUDE, "-p", "--model", model, "--output-format", "json", "--no-session-persistence", "--system-prompt-file", system_file()] + LEAN,
                          input=prompt, capture_output=True, text=True, encoding="utf-8", timeout=120, cwd=HERE)
    d = json.loads(done.stdout)
    if d.get("is_error"):
        raise ValueError(d.get("result") or "the model call failed")
    u = d["usage"]
    used = u["input_tokens"] + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0)
    note = f"{model.replace('claude-', '')} lean | {used:,} tokens in | ${d.get('total_cost_usd', 0):.3f} | {time.time() - start:.1f} s"
    return d.get("result", "").strip(), note, d.get("total_cost_usd", 0)


def full(q, past, state):
    """One turn of full Claude Code inside this window. Later turns resume the same session."""
    request = re.sub(r"^/full\s*", "", q, flags=re.I)
    if past:
        request = f"{past}\nNow: {request}"
    command = [CLAUDE, "-p", "--model", OPUS, "--permission-mode", PERMISSION, "--output-format", "stream-json", "--verbose"]
    if state.get("session"):
        command += ["--resume", state["session"]]
    start = time.time()
    answer = ""
    proc = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8")
    spinner = Spinner("Working")
    spinner.__enter__()
    try:
        proc.stdin.write(request)
        proc.stdin.close()
        for line in proc.stdout:
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if event.get("type") not in ("assistant", "user", "result"):
                continue
            spinner.__exit__()
            if event["type"] == "assistant":
                for block in event["message"]["content"]:
                    if block["type"] == "text" and block["text"].strip():
                        say(block["text"].strip())
                    elif block["type"] == "tool_use":
                        what = block["input"].get("description") or block["input"].get("command") or block["input"].get("file_path") or ""
                        what = " ".join(str(what).split())[:max(20, width() - len(block["name"]) - 6)]
                        print(f"\n{paint('32', '⏺')} {paint('1', block['name'])}({what})")
            elif event["type"] == "user":
                content = event["message"]["content"]
                for block in content if isinstance(content, list) else []:
                    if block.get("type") != "tool_result":
                        continue
                    result = block.get("content")
                    if isinstance(result, list):
                        result = "\n".join(part.get("text", "") for part in result if isinstance(part, dict))
                    rows = [r for r in str(result or "").split("\n") if r.strip()] or ["(no output)"]
                    more = f" … +{len(rows) - 1} lines" if len(rows) > 1 else ""
                    print(dim(f"  ⎿  {rows[0].strip()[:max(20, width() - 22)]}{more}"))
            else:
                state["session"] = event.get("session_id")
                answer = (event.get("result") or "").strip()
                state["cost"] = event.get("total_cost_usd", 0)
                u = event.get("usage", {})
                used = u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0)
                print(dim(f"\n  opus-5-6 full · {used:,} tokens in · ${event.get('total_cost_usd', 0):.3f} · {time.time() - start:.1f}s"))
                continue
            spinner = Spinner("Working")
            spinner.__enter__()
        proc.wait()
    finally:
        spinner.__exit__()
        if proc.poll() is None:
            proc.terminate()
    if not answer:
        raise ValueError("full Claude gave no answer")
    return answer


def log(row):
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps({"at": int(time.time()), **row}) + "\n")


def stats(days=7):
    try:
        with open(LOG, encoding="utf-8") as f:
            rows = [json.loads(line) for line in f if line.strip()]
    except FileNotFoundError:
        rows = []
    rows = [r for r in rows if r["at"] >= time.time() - days * 86400]
    asked = [r for r in rows if "path" in r]
    if not asked:
        return f"No questions logged in the last {days} days."
    alone = [r for r in asked if r["path"] == "lean"]
    other = [r for r in asked if r["path"] != "lean"]
    bad = sum(1 for r in rows if r.get("bad") == "lean")
    mean = lambda group: f"${sum(r['cost'] for r in group) / len(group):.3f}" if group else "none yet"
    return (f"Last {days} days: {len(asked)} questions.\n"
            f"Lean answered alone: {len(alone)} ({len(alone) / len(asked):.0%}).\n"
            f"Lean answers marked bad: {bad} of {len(alone)}.\n"
            f"Cost per question: lean {mean(alone)}, full {mean(other)}.")


def context(turns):
    return "".join(f"Earlier question: {a}\nEarlier answer: {b[:800]}\n" for a, b in turns)


def ask(q, history, state):
    past = context(history[-3:])
    path, spent = "full", 0
    if not real_work(q):
        with Spinner("Thinking"):
            text, note, spent = lean(q, past)
        path = "passed"
        if PASS not in text:
            log({"path": "lean", "model": pick(q), "cost": spent})
            state["last"] = ("lean", q)
            history.append((q, f"{text} [answered in lean mode]"))
            say(text)
            print(dim("  " + note.replace(" | ", " · ")))
            return
    # Full Claude already holds its own turns. It only needs the lean ones since then.
    unseen = context(history[state.get("seen", 0):][-6:])
    answer = full(q, unseen, state)
    log({"path": path, "model": OPUS, "cost": spent + state.pop("cost", 0)})
    state["last"] = ("full", q)
    history.append((q, f"{answer} [answered in full mode]"))
    state["seen"] = len(history)


def more_waiting():
    """True when more of a pasted block is still arriving."""
    if not WINDOWS:
        return bool(select.select([sys.stdin], [], [], 0.05)[0])
    time.sleep(0.05)
    return sys.stdin.isatty() and msvcrt.kbhit()  # select() cannot watch a keyboard on Windows


def read():
    """The input box: a rule above and below while typing, then only the message stays."""
    if TTY:
        rule = dim("─" * width())
        sys.stdout.write(f"\n{rule}\n\n{rule}\n{dim('  ⏵⏵ lean mode on · /full for full Claude')}\033[2A\r")
        sys.stdout.flush()
    try:
        lines = [input("❯ ")]
    except (EOFError, KeyboardInterrupt):
        if TTY:
            sys.stdout.write("\n\n")
        raise
    # A pasted block arrives all at once: keep it as one question.
    while more_waiting():
        line = sys.stdin.readline()
        if not line:
            break
        lines.append(line.rstrip("\n"))
    q = "\n".join(lines).strip()
    if TTY:
        rows = sum(max(1, math.ceil((len(line) + 2) / width())) for line in lines)
        sys.stdout.write(f"\033[{rows + 2}A\r\033[J")
        if q:
            shown = q.replace("\n", "\n  ")
            print("\n" + dim("❯ " + shown))
        sys.stdout.flush()
    return q


def main():
    if WINDOWS:
        os.system("")  # turns on color codes in the older console
        for stream in (sys.stdin, sys.stdout, sys.stderr):
            stream.reconfigure(encoding="utf-8", errors="replace")
    os.makedirs(HERE, mode=0o700, exist_ok=True)
    banner()
    history, state = [], {}
    while True:
        try:
            q = read()
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if q == "/exit":
            return
        if not q:
            continue
        if q == "-":
            if "last" in state:
                mode, asked = state.pop("last")
                log({"bad": mode, "question": asked[:200]})
                print(dim("  marked bad"))
            else:
                print(dim("  nothing to mark"))
            continue
        if q == "/stats":
            say(stats())
            continue
        try:
            ask(q, history, state)
        except KeyboardInterrupt:
            print("\n  [stopped]")
        except (OSError, ValueError, KeyError, subprocess.TimeoutExpired) as error:
            print(f"No answer: {error}")


if __name__ == "__main__":
    main()
