"""Installs into a throwaway home folder and asks one lean and one full question."""
import os, pathlib, shutil, subprocess, tempfile, time

root = pathlib.Path(__file__).resolve().parent.parent
home = pathlib.Path(tempfile.mkdtemp(prefix="smoke home "))
(home / "stand-in").mkdir()
shutil.copy(root / "ci" / "fake_claude", home / "stand-in" / "claude")
(home / "stand-in" / "claude").chmod(0o755)
env = {**os.environ, "HOME": str(home), "PATH": f"{home / 'stand-in'}{os.pathsep}{os.environ['PATH']}"}
env.pop("CENTSIBLE_CONTEXT", None)

subprocess.run(["sh", str(root / "install.sh")], env=env, check=True)
proc = subprocess.Popen([str(home / ".local" / "bin" / "centsible-llm")], env=env, text=True,
                        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
# Lines that arrive together count as one pasted question, so type them apart.
for line in ("what does git rebase do", "fix the login bug", "/stats", "/exit"):
    proc.stdin.write(line + "\n")
    proc.stdin.flush()
    time.sleep(3)
output = proc.communicate(timeout=60)[0]
assert proc.returncode == 0, output
print(output)
for expected in ("lean answer", "2 questions", "Lean answered alone: 1"):
    assert expected in output, expected
print("smoke test passed")
