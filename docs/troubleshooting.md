# Troubleshooting and Uninstall

## Problems
| You see | Do this |
|---|---|
| `Install Claude Code first` | Install Claude Code, sign in, and run the installer again |
| `Python 3.9 or later is needed` | Install a newer Python |
| `centsible-llm: command not found` | Add `~/.local/bin` to your PATH and open a new terminal |
| `No answer:` followed by an error | Run `claude` alone to check your sign-in and usage limit. Then ask again. |
| `full Claude gave no answer` | Ask again. If it fails again, run the request in `claude`. |
| Full mode does not edit or run things | Set `CENTSIBLE_PERMISSION` to `acceptEdits` or `auto` |
| A question took the wrong path | Use `/full`, and report the question in a GitHub issue |

## Update
```
cd centsible-llm
git pull
./install.sh
```

## Uninstall
```
rm -rf ~/.local/share/centsible-llm ~/.local/bin/centsible-llm
```
To remove your log also: `rm -rf ~/.centsible-llm`

On Windows, update with `install.ps1`. To uninstall, delete the folder `.local\share\centsible-llm` and the file `.local\bin\centsible-llm.exe` in your user folder.

If you used pipx: `pipx uninstall centsible-llm`
