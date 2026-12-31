# PLUS

> 一门从零自己设计的编程语言：每条指令用 `|` 收尾，文字用 `//…//` 包起来，变量改错了可以退回去。

当前版本 **2.2** · 解释器用 Python 写（只用标准库）· 许可证 **GPL-3.0**

---

## 这是什么

PLUS 不是又一层语法糖，而是一套**从语法规则开始重新定**的小语言。规则是先定死的：怎么导库、怎么输入、怎么输出、文字怎么表示、每条指令怎么结尾、定义写在哪里。然后照着这套规则，用 Python 写了一个完整的解释器，配一个 VS Code 扩展。

它最特别的地方是三样东西：**可恢复变量、可恢复数组、可恢复函数**。名字改错了、数组被 `push` 乱了、某个函数把全局状态搞脏了，都能往回退——默认能退 5 步。

---

## 和常见语言哪里不一样

| 事情 | 一般语言 | PLUS |
| --- | --- | --- |
| 一句结束 | `;` 或换行 | `\|` |
| 文字 | `"hello"` | `//hello//` |
| 注释 | `//` 或 `#` | `~` |
| 赋值 | `=` | `<-` |
| 输出 | `print(...)` | `output ...` |
| 输入 | `input()` | `input(变量)` |
| 导库 | `import` / `#include` | `get math` |
| 函数 | `def` / `func` | `craft` |
| 返回 | `return` | `give` |
| 条件 | `if` / `else` | `when` / `other` |
| 循环 | `for` / `while` | `loop` |
| 类型声明 | `int x` 或 `x: int` | `box int x` |
| 定义位置 | 随便 | 全部写在 `main.plus` 之前 |
| 撤销 | 没有 | `recover` / `trail`，默认 5 步 |

类型词放在**名字前面**，读起来像一句话：`box int 血瓶 <- 3 |`，念作"int 血瓶 等于 3"。

---

## 30 秒跑起来

需要 Python 3.8 以上，不用装任何依赖。

```bat
git clone https://github.com/<你的用户名>/plus-lang.git
cd plus-lang
py plus_run.py examples/01_你好.plus
```

不带参数运行 `py plus_run.py` 会问你要跑哪个文件；加 `--check` 只检查语法不执行。

---

## 一个完整的文件长什么样

```plus
get math |                  ~ 导头文件
backup 5 |                  ~ 备份步数，默认就是 5

hold 圆周率 <- 3.14159 |     ~ 全局变量

craft 圆面积(r) {            ~ 普通函数
    give 圆周率 * r * r |
}

safe craft 放大(r) {         ~ 可恢复函数
    圆周率 <- 圆周率 + 1 |
    give r * 2 |
}

main.plus {                 ~ 唯一入口，必须写在最后
    box 半径 <- 5 |
    output //面积是：// 圆面积(半径) |
}
```

**顺序铁律**：`get`、`backup`、`hold`、`craft`、`safe craft` 这些定义全部写在 `main.plus` 上面；`main.plus` 只能有一个，而且是文件的最后一块。

---

## 数据类型

| 类型 | 写法 |
| --- | --- |
| 整数 int | `42` |
| 小数 float | `3.14` |
| 文字 string | `//小明//` |
| 布尔 bool | `true` / `false` / `none` |
| 数组 array | `<1, 2, 3>`、空数组 `<>` |
| 字典 dict | `<//小明//: 95, //小红//: 88>` |

取元素 `数组[0]`、`字典[//键//]`；放值 `数组[0] <- 9 |`。数组和字典是可变的，这正是"可恢复"要盯住的地方。

### 要不要限定类型，自己定

不写类型词就是万能变量，什么都能装：

```plus
box 名字 <- //小明// |
名字 <- 42 |
```

在名字前面加一个类型词，就变成"只装这一种东西"：

```plus
box int 血瓶 <- 3 |
血瓶 <- 3.0 |        ~ 收下，自动变成 3
血瓶 <- 2.5 |        ~ 报错
```

```
× line 2 ▸ int variable 血瓶 only accepts whole numbers, not 2.5 (declare it as: box float 血瓶 <- ...)
```

`int` 收整数（`3.0` 自动转 `3`，`2.5` 报错）；`float` 收数字（`4` 自动转 `4.0`）；`bool` 只收 `true` / `false`。声明之后每次赋值都要过这一关。

`type()` 返回的名字是 `int` / `float` / `bool` / `string` / `array` / `dict` / `none`。整个语言的保留字、类型词、报错信息都是英文，中文只用在注释、变量名和输出文字里。

---

## 控制流

```plus
when (分数 >= 90) {
    output //优秀// |
} other when (分数 >= 60) {
    output //及格// |
} other {
    output //不及格// |
}

loop (生命值 > 0) { … }        ~ 条件成立就一直转
loop 5 times { … }            ~ 固定次数
loop 元素 in 数组 { … }        ~ 遍历数组 / 字典 / 文字

stop |                        ~ 跳出整个循环
skip |                        ~ 跳过这一圈
```

真值规则：`0`、空文字、空数组、空字典、`none` 算假，其余都算真。

运算符：`+ - * / % **`、`== != < > <= >=`、`and or not`、`in`。`+` 也能拼文字。

---

## 函数

```plus
craft 打招呼(名字) {
    output //你好，// 名字 |
    give 1 |
}
```

函数可以写任意多个，可以互相调用，也可以自己调自己。函数里能用 `box` 造自己的变量，也能看见并修改全局变量。

---

## 可恢复机制

这是 PLUS 独有的部分。每一条改变状态的指令都会留一份备份，**默认记住最近 5 步**，`backup N` 可以改（上限 50）。

### 可恢复变量

```plus
生命值 <- 80 |
生命值 <- 50 |
recover 生命值 |        ~ 退一步，变回 80
recover 生命值 2 |      ~ 退两步
recover 生命值 all |    ~ 一直退到最初
trail 生命值 |          ~ 问一句：还能退几步
```

### 可恢复数组

`push`、下标赋值、`set` 都会被记下来：

```plus
box 背包 <- <//木剑//, //面包//> |
push(背包, //火把//) |
背包[0] <- //铁剑// |
recover 背包 |          ~ 铁剑变回木剑
recover 背包 |          ~ 火把消失
```

### 可恢复函数

在 `craft` 前面加 `safe`，这个函数每次调用都会整份记账：

```plus
safe craft 打副本() {
    体力 <- 体力 - 40 |
    金钱 <- 金钱 + 20 |
}

打副本() |
recover 打副本 |        ~ 这次调用造成的所有改动，一并撤销
```

### 整个程序后退

```plus
recover all |           ~ 退回上一次操作之前
recover all 3 |         ~ 退三次操作
```

`recover 某个变量` 只退你点名的那个；`recover all` 退的是整个程序。恢复本身不产生新的备份。

---

## 错误处理

```plus
attempt {
    output 10 / 0 |
} rescue 错误 {
    output //出错了：// 错误 |
}
```

`crash //说明// |` 可以主动报错。所有报错都带行号，函数里的错还会写明是哪个函数抛的。

---

## 内置函数与头文件

| 头文件 | 提供 |
| --- | --- |
| 不需要 `get` | `length` `size` `type` `tostring` `tonumber` `push` `pop` `at` `set` `keys` `has` `del` `sort` `reverse` `join` `sum` |
| `get math` | `abs` `round` `floor` `ceil` `sqrt` `power` `max` `min` `sin` `cos` `tan` `pi` `e` |
| `get text` | `upper` `lower` `split` `find` `replace` `trim` `substr` `contains` `repeat` `starts` `ends` |
| `get random` | `random` `randint(a, b)` `choice` |
| `get file` | `read` `write` `append` `exists`（路径相对脚本所在文件夹） |
| `get time` | `now` `sleep` |
| `get system` | `args` `exit` `version` |

---

## VS Code 扩展

在 VS Code 扩展面板里搜 **PLUS 语言** 直接装（作者 `qiqidog`），或者从 [Releases](../../releases) 下载 `.vsix` 手动安装。详细步骤（含设置项和排错）见 **[INSTALL.md](INSTALL.md)**。

仓库里的 `extension/` 是扩展源码，想自己打包就运行 `py build_vsix.py`，产物是 `PLUS语言.vsix`。

手动装还有两种办法，改本地文件时用得上：

1. 在 VS Code 扩展面板右上角点 `...`，选"从 VSIX 安装"，挑 `PLUS语言.vsix`；
2. 或者直接把 `extension/` 文件夹拷到 `%USERPROFILE%\.vscode\extensions\plus.plus-language-2.2.0`。

装完能做这些事：`.plus` 文件语法高亮、22 个代码片段、**Ctrl+F5** 一键运行当前文件、命令面板里 `PLUS: 检查语法`。解释器路径可以在设置里用 `plus.pythonPath` 和 `plus.interpreter` 改。

---

## 目录结构

```
plus-lang/
├─ plus_run.py                解释器本体（单文件，约 1700 行）
├─ examples/                  10 个示例程序，从你好世界到成绩单
├─ tests/                     5 个回归测试
├─ docs/
│  ├─ 语言参考.md              中文完整参考
│  └─ LANGUAGE.md              English reference
├─ extension/                 VS Code 扩展源码
├─ build_vsix.py              一条命令把 extension/ 打包成 .vsix
├─ CHANGELOG.md               版本变更记录
└─ README.en.md               English README
```

跑测试：

```bat
py plus_run.py --check examples/09_自测.plus
py plus_run.py examples/09_自测.plus        ~ 21 项自检，应该全绿
py plus_run.py tests/综合.plus
```

---

## 示例一览

| 文件 | 看什么 |
| --- | --- |
| `01_你好.plus` | 最小可运行程序 |
| `02_判断和循环.plus` | `when` / `loop` |
| `03_数组和字典.plus` | 集合操作 |
| `04_可恢复变量.plus` | `recover` / `trail` |
| `05_可恢复数组.plus` | 撤销 `push` 和下标赋值 |
| `06_可恢复函数.plus` | `safe craft` 整份回滚 |
| `07_综合_成绩单.plus` | 多函数配合 |
| `08_猜数字游戏.plus` | `input` 交互 |
| `09_自测.plus` | 21 项自动检查 |
| `10_三种类型.plus` | `int` / `float` / `bool` |

---

## 已知边界

- 备份是**按指令**记的：一条指令改了三样东西，算一步。
- 循环里用 `box` 造的变量每圈都是新的，它的备份不跨圈；要跨圈请用全局变量。
- 每个名字最多留 `backup` 步（默认 5），更早的会被挤掉。
- 类型词只管单个变量：数组、字典本身不带类型，别写 `box int 列表 <- <1,2> |`。
- 函数参数暂时不能写类型词，进函数后再用带类型的 `box` 接一下。
- 同一行里的 `//` 必须成对：`//A// 变量 //B//` 会错位。
- 示例 `01` `02` `08` 需要输入，非交互运行时会提示 `input has nothing left to read`。

---

## 许可证

[GPL-3.0](LICENSE) —— 可以自由使用、修改、分发，但分发时**必须也以 GPL-3.0 开源**，不能变成闭源产品独占。
