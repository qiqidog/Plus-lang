# Installing the PLUS extension

Syntax highlighting, snippets, one-key run and syntax checking for `.plus` files.

Published by **qiqi dog** (`qiqidog`).

---

## Option 1: from the VS Code Marketplace (recommended)

1. Open VS Code and press `Ctrl + Shift + X` to open the Extensions view
2. Type **PLUS** in the search box
3. Pick the one published by `qiqidog` and click **Install**
4. Open the Command Palette with `Ctrl + Shift + P`, run `Developer: Reload Window` so the extension activates

You can also open the listing directly and hit the green button:

https://marketplace.visualstudio.com/items?itemName=qiqidog.plus-language

> If the search returns nothing, the extension has not been published yet — use Option 2 instead.

---

## Option 2: from a VSIX file (works offline)

Useful on a slow network, or when you want one specific version.

1. Go to this repository's **Releases** page and download `PLUS语言.vsix`
2. In VS Code press `Ctrl + Shift + X` to open the Extensions view
3. Click the `...` menu at the top right of the panel and choose **Install from VSIX...**
4. Select the downloaded `.vsix` file, then reload the window

Or from a terminal:

```bat
code --install-extension PLUS语言.vsix
```

---

## What you get

| Action | Result |
| --- | --- |
| Open any `.plus` file | Highlighting, bracket matching, `~` comments in colour |
| Press `Ctrl + F5` | Runs the current `.plus` file, output in the terminal |
| `Ctrl + Shift + P` → `PLUS: Check syntax` | Parses without executing |
| Type `when` / `loop` / `craft` / `recover` etc. | Snippet pops up, press `Tab` to expand |

The 22 snippets cover: variable declarations (including the `int` / `float` / `bool` type words), `when` / `other`, all three `loop` forms, `craft` / `safe craft`, `attempt` / `rescue`, and the three `recover` variants.

---

## Settings

Press `Ctrl + ,` and search for `plus`:

| Setting | Default | Purpose |
| --- | --- | --- |
| `plus.pythonPath` | `python` | Which Python runs the interpreter; absolute paths are fine |
| `plus.interpreter` | empty | Path to `plus_run.py`; leave empty to use the one in the workspace |

On Windows, if `python` is not recognised, set it to `py`, for example:

```
C:\Users\<you>\AppData\Local\Python\pythoncore-3.15-64\python.exe
```

---

## Troubleshooting

**Ctrl+F5 does nothing**
Check `plus.pythonPath`. Run `py --version` in a terminal to confirm Python is on PATH.

**Cannot find plus_run.py**
Put `plus_run.py` in the folder you have open, or point `plus.interpreter` at its absolute path.

**No colours at all**
Click the language mode in the bottom-right corner and choose `PLUS`. If it is not listed, the extension is not installed or the window was not reloaded.

**The program just sits there**
It is probably waiting for `input(...)`. Type something in the terminal and press Enter.

---

## Uninstall

In the Extensions view, find PLUS, click the gear icon and choose **Uninstall**.
