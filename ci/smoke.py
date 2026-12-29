"""Installs into a throwaway home folder and asks one lean and one full question."""
import os, pathlib, shutil, subprocess, sys, tempfile, time

root = pathlib.Path(__file__).resolve().parent.parent
home = pathlib.Path(tempfile.mkdtemp(prefix="smoke home "))
(home / "stand-in").mkdir()
windows = os.name == "nt"
if windows:  # a command script, as an npm install of Claude gives: the harder case for arguments
    shutil.copy(root / "ci" / "fake_claude", home / "stand-in" / "fake_claude")
    (home / "stand-in" / "claude.cmd").write_text(f'@"{sys.executable}" "%~dp0fake_claude" %*\n')
else:
    shutil.copy(root / "ci" / "fake_claude", home / "stand-in" / "claude")
    (home / "stand-in" / "claude").chmod(0o755)
env = {**os.environ, "HOME": str(home), "USERPROFILE": str(home), "PATH": f"{home / 'stand-in'}{os.pathsep}{os.environ['PATH']}"}
env.pop("CENTSIBLE_CONTEXT", None)

installer = ["powershell", "-ExecutionPolicy", "Bypass", "-File", str(root / "install.ps1")] if windows else ["sh", str(root / "install.sh")]
subprocess.run(installer, env=env, check=True)
proc = subprocess.Popen([str(home / ".local" / "bin" / ("centsible-llm.exe" if windows else "centsible-llm"))], env=env, text=True, encoding="utf-8",
                        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
# Lines that arrive together count as one pasted question, so type them apart.
for line in ('what does "git rebase" do & why is it 100% safe', "fix the login bug", "/stats", "/exit"):
    proc.stdin.write(line + "\n")
    proc.stdin.flush()
    time.sleep(3)
output = proc.communicate(timeout=120)[0]
assert proc.returncode == 0, output
sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # the Windows log default cannot print the box lines
print(output)
for expected in ("lean answer", "2 questions", "Lean answered alone: 1"):
    assert expected in output, expected
print("smoke test passed")
