# 安装 PLUS 扩展

给 `.plus` 文件加上语法高亮、代码片段、一键运行和语法检查。

---

## 方式一：从 VS Code 插件市场装（推荐）

1. 打开 VS Code，按 `Ctrl + Shift + X` 打开扩展面板
2. 搜索框输入 **PLUS 语言**
3. 找到作者是 `qiqidog` 的那个，点 **Install**
4. 装完按 `Ctrl + Shift + P`，输入 `Reload Window` 回车，让扩展生效

也可以直接打开市场页面点绿色按钮：

https://marketplace.visualstudio.com/items?itemName=qiqidog.plus-language

> 如果搜不到，说明还没发布上去，先用方式二。

---

## 方式二：从 VSIX 文件装（离线也能用）

适合网络不好、或者想装某个特定版本。

1. 到本仓库的 **Releases** 页面，下载 `PLUS语言.vsix`
2. VS Code 里按 `Ctrl + Shift + X` 打开扩展面板
3. 点面板右上角的 `...`，选 **Install from VSIX...**
4. 选中下载好的 `.vsix` 文件，装完重启窗口

命令行装也行：

```bat
code --install-extension PLUS语言.vsix
```

---

## 装完怎么用

| 操作 | 效果 |
| --- | --- |
| 打开任意 `.plus` 文件 | 语法高亮、括号配对、`~` 注释变色 |
| 按 `Ctrl + F5` | 运行当前 `.plus` 文件，输出在终端里 |
| `Ctrl + Shift + P` → `PLUS: 检查语法` | 只检查语法，不执行 |
| 输入 `when` / `loop` / `craft` / `recover` 等 | 弹出代码片段，按 `Tab` 展开 |

22 个代码片段覆盖：变量声明（含 `int` / `float` / `bool` 三种类型词）、`when` / `other`、三种 `loop`、`craft` / `safe craft`、`attempt` / `rescue`、`recover` 的三个用法。

---

## 设置项

打开 `Ctrl + ,`，搜索 `plus`：

| 设置 | 默认值 | 作用 |
| --- | --- | --- |
| `plus.pythonPath` | `python` | 用哪个 Python 跑解释器，可以填绝对路径 |
| `plus.interpreter` | 空 | 指定 `plus_run.py` 的位置，留空则用工作区里的 |

Windows 上如果 `python` 不认，改成 `py` 或者填完整路径，例如：

```
C:\Users\你的用户名\AppData\Local\Python\pythoncore-3.15-64\python.exe
```

---

## 出问题怎么办

**按 Ctrl+F5 没反应**
检查设置里的 `plus.pythonPath`，在终端里敲 `py --version` 看能不能出结果。

**提示找不到 plus_run.py**
把 `plus_run.py` 放到当前打开的文件夹里，或者在 `plus.interpreter` 里填它的绝对路径。

**代码全是黑白没有高亮**
右下角语言模式点一下，选 `PLUS`。如果列表里没有，说明扩展没装好或者没重载窗口。

**程序卡住不动**
可能是程序在等 `input(...)` 输入。在终端里敲内容回车就行。

---

## 卸载

扩展面板里找到 PLUS 语言，点齿轮 → **Uninstall**。

---

English version: [INSTALL.en.md](INSTALL.en.md)
