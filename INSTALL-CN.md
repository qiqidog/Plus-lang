# PLUS 语言

为 `.plus` 文件提供语法高亮、代码片段、一键运行和语法检查。

PLUS 是一门自己设计的编程语言：每条指令用 `|` 收尾，文字用 `//…//` 包起来，变量改错了能退回去。

---

## 功能

**语法高亮** —— 保留字、文字 `//…//`、注释 `~`、数字、运算符、类型词 `int` / `float` / `bool` 分色显示，括号自动配对。

**22 个代码片段** —— 敲前缀按 `Tab` 展开：

| 前缀 | 展开成 |
| --- | --- |
| `main` | `main.plus { … }` 入口块 |
| `hold` / `box` | 全局变量 / 局部变量声明 |
| `boxint` / `boxfloat` / `boxbool` | 带类型词的变量声明 |
| `when` / `whenelse` | 条件判断 |
| `loop` / `loopN` / `loopin` | 条件循环 / 固定次数 / 遍历 |
| `craft` / `safecraft` | 普通函数 / 可恢复函数 |
| `attempt` | 错误捕获 |
| `recover` / `recoverN` / `recoverall` | 退一步 / 退 N 步 / 整个程序后退 |
| `safe` | `recover` + `trail` 组合 |

**一键运行** —— 打开 `.plus` 文件按 `Ctrl+F5`，输出直接显示在终端里。

**语法检查** —— 命令面板里执行 `PLUS: 检查语法`，只解析不执行，写代码时随时查错。

---

## 安装后要先准备两样东西

1. **Python**（3.8 以上）。Windows 上一般敲 `py`，macOS / Linux 敲 `python3`。
2. **`plus_run.py`** —— 解释器本体。

把 `plus_run.py` 放这三种位置的任意一种：

- 当前打开的工作区根目录；
- 用户目录下的 `plus\plus_run.py`（如 `C:\Users\你\plus\plus_run.py`）；
- 任意位置，然后在设置里把 `plus.interpreter` 填成它的绝对路径。

解释器下载与语言文档：https://github.com/qiqidog/plus-lang

---

## 设置项

打开 `Ctrl + ,`，搜索 `plus`：

| 设置 | 默认值 | 作用 |
| --- | --- | --- |
| `plus.pythonPath` | `python` | 用哪个 Python 跑解释器。Windows 上通常改成 `py` |
| `plus.interpreter` | 空 | `plus_run.py` 的绝对路径，留空则用工作区里的 |

---

## 语法速览

```plus
get math |
backup 5 |

hold 圆周率 <- 3.14159 |

craft 圆面积(r) {
    give 圆周率 * r * r |
}

safe craft 放大(r) {
    圆周率 <- 圆周率 + 1 |
    give r * 2 |
}

main.plus {
    box int 半径 <- 5 |
    output //面积是：// 圆面积(半径) |
}
```

定义（`get` / `backup` / `hold` / `craft` / `safe craft`）全部写在 `main.plus` 上面，`main.plus` 只能有一个且必须是最后一块。

---

## 常见问题

**按 Ctrl+F5 没反应**
检查 `plus.pythonPath`。在终端里敲 `py --version` 看有没有输出。

**提示找不到 plus_run.py**
把 `plus_run.py` 放进当前打开的文件里，或者在 `plus.interpreter` 填绝对路径。

**没有高亮**
右下角语言模式点一下选 `PLUS`。列表里没有就说明刚装完还没重载窗口：`Ctrl+Shift+P` → `Developer: Reload Window`。

**程序停住不动**
多半在等 `input(...)` 输入，在终端里敲内容回车即可。

---

## 链接

- 语言参考（中文）：https://github.com/qiqidog/plus-lang/blob/main/docs/语言参考.md
- Language reference (English)：https://github.com/qiqidog/plus-lang/blob/main/docs/LANGUAGE.md
- 安装与排错：https://github.com/qiqidog/plus-lang/blob/main/INSTALL.md

---

本项目采用 GPL-3.0：可自由使用与修改，分发时须同样以 GPL-3.0 开源。
