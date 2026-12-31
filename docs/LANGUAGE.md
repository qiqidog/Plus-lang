# The PLUS Language Reference (v2.2)

PLUS is a small programming language with its own rules: **libraries come in with `get`, input uses `input(var)`, output uses `output`, text is wrapped in `//…//`, every definition sits above `main.plus`, and every instruction ends with `|`**. On top of that it adds three features you will not find in mainstream languages: **recoverable variables, recoverable arrays and recoverable functions**.

---

## 1. What a complete file looks like

```plus
get math |                 ~ (1) include a library
backup 5 |                 ~ (2) how many steps to keep (default 5)

hold pi <- 3.14159 |       ~ (3) global variable

craft area(r) {            ~ (4) ordinary function
    give pi * r * r |
}

safe craft zoom(r) {       ~ (5) recoverable function
    pi <- pi + 1 |
    give r * 2 |
}

main.plus {                ~ (6) the only entry point, always last
    box radius <- 5 |
    output //area is: // area(radius) |
}
```

**The order rule**: the definition area (`get` / `backup` / `hold` / `craft` / `safe craft`) goes above `main.plus`. There must be exactly one `main.plus`, and it must be the last block in the file.

---

## 2. Basic rules

| What | How to write it |
| --- | --- |
| End of an instruction | `\|` (a vertical bar) |
| Comment | `~` to the end of the line |
| Text | `//hello//`; to write a slash inside use `\//` |
| Assignment | `name <- value \|` |
| Global variable | `hold name <- value \|` (definition area only), typed: `hold int name <- 0 \|` |
| Local variable | `box name <- value \|` (inside a block only), typed: `box float name <- 0 \|` |
| Booleans | `true` / `false` / `none` (English only) |
| Input | `input(var) \|` — turns the text into a number when it looks like one |
| Output | `output value value value \|` — parts are joined automatically |

---

## 3. Types

| Type | Example |
| --- | --- |
| int | `42` |
| float | `3.14` |
| string | `//Alex//` |
| bool | `true`, `false` |
| array | `<1, 2, 3>`, empty array `<>` |
| dict | `<//Alex//: 95, //Mia//: 88>` |

Reading an element: `array[0]`, `dict[//key//]`. Writing one: `array[0] <- 9 |`.
Arrays and dicts are **mutable** — which is exactly why PLUS needs the recoverable feature.

### Type declarations (English since 2.2)

Put a type word **in front of the variable name** to lock the variable to one kind of value:

```plus
hold int highScore <- 100 |
hold float passLine <- 0.6 |
hold bool cleared <- false |

box int hp <- 3 |
box float speed <- 12.5 |
box bool hasKey <- true |
```

| Type word | Accepts | Automatic conversion |
| --- | --- | --- |
| `int` | whole numbers | `3.0` becomes `3`; `2.5` is an error |
| `float` | any number | `4` becomes `4.0` |
| `bool` | `true` / `false` | rejects `1`, `0`, text |

Once declared, **every assignment runs through this check** — no exceptions:

```plus
box int hp <- 3 |
hp <- 2.5 |
```

```
× line 2 ▸ int variable hp only accepts whole numbers, not 2.5 (declare it as: box float hp <- ...)
```

A declaration without a type word still accepts anything (`box name <- value |`).
Putting the type word before the name is a deliberate departure from `int x = 5` and `x: int`: it reads like a sentence — "int hp equals 3".

`type()` returns English names too: `int` / `float` / `bool` / `string` / `array` / `dict` / `none`.

---

## 4. Operators

```
+  -  *  /  %  **        arithmetic (+ also joins text)
== != <  >  <= >=        comparison
and  or  not             logic
in                       membership
```

Truthiness: `0`, empty text, empty array, empty dict and `none` are false; everything else is true.

---

## 5. Control flow

```plus
when (condition) { … } other { … }

when (score >= 90) { … } other when (score >= 60) { … } other { … }

loop (condition) { … }     ~ repeat while the condition holds
loop 5 times { … }         ~ repeat a fixed number of times
loop item in array { … }   ~ iterate an array, dict or string

stop |                     ~ leave the whole loop
skip |                     ~ skip this round
```

---

## 6. Functions

```plus
craft name(param1, param2) {
    …
    give result |          ~ return; a bare give | returns none
}
```

- You may define as many functions as you like; they can call each other and themselves (recursion works).
- Functions can read and change global variables.
- Variables created inside a function use `box`.

---

## 7. The recoverable mechanism (the signature feature)

Every instruction that changes state leaves a backup. **The last 5 steps are kept by default**; `backup N` changes that.

### 7.1 Recoverable variables

```plus
hp <- 80 |
hp <- 50 |
recover hp |        ~ one step back: 80
recover hp 2 |      ~ two steps back
recover hp all |    ~ all the way to the first value
trail hp |          ~ how many steps are still available
```

### 7.2 Recoverable arrays

`push`, index assignment and `set` are all recorded:

```plus
box bag <- <//wooden sword//, //bread//> |
push(bag, //torch//) |
bag[0] <- //iron sword// |
recover bag |       ~ the iron sword turns back into a wooden sword
recover bag |       ~ the torch disappears
```

### 7.3 Recoverable functions

Add `safe` in front of `craft` and every call is booked as one whole step:

```plus
safe craft raid() {
    stamina <- stamina - 40 |
    gold <- gold + 20 |
}

raid() |
recover raid |      ~ undo everything that call changed
```

### 7.4 Whole-program rollback

```plus
recover all |       ~ undo the last operation of the whole program
recover all 3 |     ~ undo three operations
```

**Note**: `recover someVar` only rolls back the variable you name; `recover all` rolls back the entire program state. Recovering never creates new backups.

---

## 8. Errors

```plus
attempt {
    output 10 / 0 |
} rescue err {
    output //oops: // err |
}
```

- `crash //message// |` raises an error on purpose.
- Error messages carry a line number; errors inside a function also name the function.
- Since 2.2 all messages are English, for example:
  `× line 5 ▸ int variable hp only accepts whole numbers, not 2.5 (declare it as: box float hp <- ...)`

---

## 9. Libraries and built-ins

| Library | Provides |
| --- | --- |
| no `get` needed | `length`/`size`, `type`, `tostring`, `tonumber`, `push`, `pop`, `at`, `set`, `keys`, `has`, `del`, `sort`, `reverse`, `join`, `sum` |
| `get math` | `abs`, `round`, `floor`, `ceil`, `sqrt`, `power`, `max`, `min`, `sin`, `cos`, `tan`, `pi`, `e` |
| `get text` | `upper`, `lower`, `split`, `find`, `replace`, `trim`, `substr`, `contains`, `repeat`, `starts`, `ends` |
| `get random` | `random`, `randint(a, b)`, `choice` |
| `get file` | `read`, `write`, `append`, `exists` (paths are relative to the script folder) |
| `get time` | `now`, `sleep` |
| `get system` | `args`, `exit`, `version` |

---

## 10. Running a program

```bat
py plus_run.py program.plus
py plus_run.py --check program.plus
py plus_run.py --version
```

Inside VS Code: open a `.plus` file and press **Ctrl+F5**; the command palette also has `PLUS: 运行当前文件` and `PLUS: 检查语法`.

---

## 11. Limits worth knowing

- A backup is counted **per instruction**: one instruction that changes three things still counts as one step.
- A `box` variable created inside a loop is rebuilt every round, so its backup does not cross rounds; use a global variable (or `hold`) if you need that.
- `recover var` only rewinds that variable's own history; it never touches anything else.
- Each name keeps at most `backup` steps (5 by default); older ones fall off.
- A type word applies to **one variable**: arrays and dicts carry no element type (`box int list <- <1,2> |` is an error — do not put a type word on an array).
- Function parameters cannot carry type words yet; assign them to a typed `box` inside the function.
