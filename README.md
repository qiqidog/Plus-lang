#  PLUS

> A programming language designed from scratch: every statement ends with `|`, text is wrapped in `//…//`, and a variable you broke can be rolled back.

Version **2.2** · Interpreter written in Python (standard library only) · License **GPL-3.0**

---

## What this is

PLUS is not another layer of syntax sugar — it is a small language whose ground rules were set first: how to import, how to read input, how to print, how to write text, how a line ends, and where definitions must live. Then a full interpreter was written in Python against those rules, with a VS Code extension on top.

Its distinguishing feature is three things that mainstream languages do not have: **recoverable variables, recoverable arrays and recoverable functions**. Rename something wrong, `push` one item too many, or let a function pollute global state — all of it can be undone. Five steps back, by default.

---

## What makes it different

| | Most languages | PLUS |
| --- | --- | --- |
| End of statement | `;` or newline | `\|` |
| Text | `"hello"` | `//hello//` |
| Comment | `//` or `#` | `~` |
| Assignment | `=` | `<-` |
| Print | `print(...)` | `output ...` |
| Input | `input()` | `input(variable)` |
| Import | `import` / `#include` | `get math` |
| Function | `def` / `func` | `craft` |
| Return | `return` | `give` |
| Condition | `if` / `else` | `when` / `other` |
| Loop | `for` / `while` | `loop` |
| Type declaration | `int x` or `x: int` | `box int x` |
| Where definitions go | anywhere | all before `main.plus` |
| Undo | none | `recover` / `trail`, 5 steps by default |

The type word sits **before** the name, so it reads like a sentence: `box int potions <- 3 |`.

---

## Run it in 30 seconds

Python 3.8+ is enough — no dependencies.

```bat
git clone https://github.com/<your-username>/plus-lang.git
cd plus-lang
py plus_run.py examples/01_你好.plus
```

Without arguments, `py plus_run.py` asks which file to run. `--check` parses without executing.

---

## A complete file

```plus
get math |                  ~ import
backup 5 |                  ~ history depth, 5 by default

hold PI_APPROX <- 3.14159 |  ~ global variable

craft area(r) {              ~ ordinary function
    give PI_APPROX * r * r |
}

safe craft grow(r) {         ~ recoverable function
    PI_APPROX <- PI_APPROX + 1 |
    give r * 2 |
}

main.plus {                 ~ the one entry point, always last
    box radius <- 5 |
    output //area is: // area(radius) |
}
```

**Hard rule:** `get`, `backup`, `hold`, `craft` and `safe craft` all go above `main.plus`. There is exactly one `main.plus`, and it is the last block in the file.

---

## Types

| Type | Literal |
| --- | --- |
| int | `42` |
| float | `3.14` |
| string | `//Alex//` |
| bool | `true` / `false` / `none` |
| array | `<1, 2, 3>`, empty `<>` |
| dict | `<//Alex//: 95, //Sam//: 88>` |

Index with `arr[0]` and `dict[//key//]`; assign with `arr[0] <- 9 |`. Arrays and dicts are mutable, which is exactly why they need the recovery mechanism.

### Optional type constraint

Without a type word, a variable accepts anything:

```plus
box name <- //Alex// |
name <- 42 |
```

Put a type word in front and it locks to one kind of value:

```plus
box int potions <- 3 |
potions <- 3.0 |        ~ accepted, becomes 3
potions <- 2.5 |        ~ error
```

```
× line 2 ▸ int variable potions only accepts whole numbers, not 2.5 (declare it as: box float potions <- ...)
```

`int` takes whole numbers (`3.0` becomes `3`; `2.5` is an error). `float` takes any number (`4` becomes `4.0`). `bool` takes only `true` / `false`. Once declared, every assignment is checked.

`type()` returns `int` / `float` / `bool` / `string` / `array` / `dict` / `none`. Keywords, type words and error messages are all English; Chinese is for comments, identifiers and printed text.

---

## Control flow

```plus
when (score >= 90) {
    output //excellent// |
} other when (score >= 60) {
    output //pass// |
} other {
    output //fail// |
}

loop (hp > 0) { … }            ~ while the condition holds
loop 5 times { … }             ~ fixed count
loop item in items { … }       ~ over arrays, dicts, strings

stop |                         ~ break out
skip |                         ~ skip to the next round
```

Falsy values are `0`, empty string, empty array, empty dict and `none`; everything else is truthy.

Operators: `+ - * / % **`, `== != < > <= >=`, `and or not`, `in`. `+` also concatenates strings.

---

## Functions

```plus
craft greet(name) {
    output //hello, // name |
    give 1 |
}
```

Write as many as you like, call them from each other, recurse freely. Functions can read and modify globals, and use `box` for their own locals.

---

## The recovery mechanism

Every statement that changes state leaves a backup. By default the last **5 steps** are kept; `backup N` changes that (max 50).

### Recoverable variables

```plus
hp <- 80 |
hp <- 50 |
recover hp |        ~ one step back, hp is 80 again
recover hp 2 |      ~ two steps
recover hp all |    ~ all the way to the beginning
trail hp |          ~ how many steps are left?
```

### Recoverable arrays

`push`, index assignment and `set` are all recorded:

```plus
box bag <- <//wood sword//, //bread//> |
push(bag, //torch//) |
bag[0] <- //iron sword// |
recover bag |       ~ iron sword back to wood sword
recover bag |       ~ torch gone
```

### Recoverable functions

Prefix `craft` with `safe` and each call is journaled as a whole:

```plus
safe craft runDungeon() {
    stamina <- stamina - 40 |
    gold <- gold + 20 |
}

runDungeon() |
recover runDungeon |    ~ undo everything that call changed
```

### Step the whole program back

```plus
recover all |           ~ undo the last operation
recover all 3 |         ~ undo three operations
```

`recover <name>` only rewinds that name; `recover all` rewinds program state. Recovering does not create new backups.

---

## Error handling

```plus
attempt {
    output 10 / 0 |
} rescue err {
    output //failed: // err |
}
```

`crash //message// |` raises on purpose. Every error carries a line number, and errors inside functions name the function.

---

## Built-ins and headers

| Header | Provides |
| --- | --- |
| none needed | `length` `size` `type` `tostring` `tonumber` `push` `pop` `at` `set` `keys` `has` `del` `sort` `reverse` `join` `sum` |
| `get math` | `abs` `round` `floor` `ceil` `sqrt` `power` `max` `min` `sin` `cos` `tan` `pi` `e` |
| `get text` | `upper` `lower` `split` `find` `replace` `trim` `substr` `contains` `repeat` `starts` `ends` |
| `get random` | `random` `randint(a, b)` `choice` |
| `get file` | `read` `write` `append` `exists` (paths relative to the script) |
| `get time` | `now` `sleep` |
| `get system` | `args` `exit` `version` |

---

## VS Code extension

Search **PLUS** in the Extensions panel and install, or grab the `.vsix` from [Releases](../../releases). Full steps, settings and troubleshooting: **[INSTALL.en.md](INSTALL.en.md)**.

The `extension/` folder holds the source; `py build_vsix.py` packs it into `PLUS语言.vsix`.

Manual install, either way:

1. In the Extensions pane, click the `...` menu → *Install from VSIX* → pick `PLUS语言.vsix`;
2. Or copy `extension/` to `%USERPROFILE%\.vscode\extensions\plus.plus-language-2.2.0`.

You get syntax highlighting for `.plus`, 22 snippets, **Ctrl+F5** to run the current file, and a `PLUS: Check syntax` command. Interpreter paths are configurable via `plus.pythonPath` and `plus.interpreter`.

---

## Layout

```
plus-lang/
├─ plus_run.py                the interpreter (single file, ~1700 lines)
├─ examples/                  10 sample programs, hello world to report cards
├─ tests/                     5 regression tests
├─ docs/
│  ├─ 语言参考.md              full reference (Chinese)
│  └─ LANGUAGE.md             full reference (English)
├─ extension/                 VS Code extension source
├─ build_vsix.py              packs extension/ into a .vsix
├─ CHANGELOG.md               release history
└─ README.md                  Chinese README
```

Run the tests:

```bat
py plus_run.py --check examples/09_自测.plus
py plus_run.py examples/09_自测.plus        ~ 21 self-checks, all should pass
py plus_run.py tests/综合.plus
```

---

## Examples

| File | What it shows |
| --- | --- |
| `01_你好.plus` | smallest runnable program |
| `02_判断和循环.plus` | `when` / `loop` |
| `03_数组和字典.plus` | collections |
| `04_可恢复变量.plus` | `recover` / `trail` |
| `05_可恢复数组.plus` | undoing `push` and index writes |
| `06_可恢复函数.plus` | rolling back a whole `safe craft` call |
| `07_综合_成绩单.plus` | several functions working together |
| `08_猜数字游戏.plus` | interactive `input` |
| `09_自测.plus` | 21 automated checks |
| `10_三种类型.plus` | `int` / `float` / `bool` |

---

## Known limits

- Backups are per *statement*: one statement that changes three things counts as one step.
- A `box` created inside a loop is fresh each round, so its history does not cross rounds — use a global if you need that.
- Each name keeps at most `backup` steps (default 5); older ones are dropped.
- Type words apply to a single variable only. Arrays and dicts are untyped: do not write `box int list <- <1,2> |`.
- Function parameters cannot carry type words yet; declare a typed `box` inside the function instead.
- `//` must be paired on the same line: `//A// var //B//` misaligns.
- Examples `01`, `02` and `08` read input, so piping nothing into them reports `input has nothing left to read`.

---

## License

[GPL-3.0](LICENSE) — use, modify and redistribute freely, but anything distributed must stay open under GPL-3.0; it cannot be turned into a closed-source product.
