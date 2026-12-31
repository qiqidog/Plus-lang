# Changelog

All notable changes to PLUS are listed here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.0.0/) and the project uses
[semantic versioning](https://semver.org/).

## [2.2] - 2026-12-30

### Changed
- License changed from MIT to **PolyForm Noncommercial 1.0.0**: free for personal
  study, research, teaching and hobby projects; commercial use is not allowed.
- The whole language is English now: keywords, type words (`int` / `float` / `bool`),
  built-in names, `type()` return values and every error message.
  The Chinese aliases `整数` / `小数` / `真假` / `长度` / `类型` / `搜索` / `替换` / `切分`
  and the value literals `真` / `假` / `空` were removed.
- Error messages now read `× line 5 ▸ …` instead of `× 第 5 行 ▸ …`.

### Fixed
- `input` used to put an empty string into the variable when standard input was
  exhausted, which later blew up as a confusing comparison error. It now fails
  cleanly with `input has nothing left to read (feed more lines)`.

## [2.1] - 2026-12-30

### Added
- Type declarations: a type word in front of the variable name locks it to one
  kind of value (`box int hp <- 3 |`). Assignment is checked every time; `int`
  accepts an integral float and converts it, `float` converts ints, `bool` only
  accepts `true` / `false`.
- VS Code extension: snippets `boxint` / `boxfloat` / `boxbool` / `holdint`, and
  a dedicated highlight colour for type words.
- `examples/10_三种类型.plus`; the self-test grew from 18 to 21 checks.

## [2.0] - 2026-12-30

### Added
- Recoverable variables: `recover name`, `recover name N`, `recover name all`,
  `trail name`.
- Recoverable arrays: `push`, index assignment and `set` are recorded and can be
  undone.
- Recoverable functions: `safe craft`, plus `recover funcName` to undo a whole call.
- Whole-program rollback: `recover all [N]`, with `backup N` for the step depth
  (default 5, max 50).
- Control flow: `when` / `other when` / `other`, `loop (condition)`,
  `loop N times`, `loop item in …`, `stop`, `skip`.
- Functions: `craft`, recursion, access to globals, `give`.
- Error handling: `attempt` / `rescue`, `crash`.
- Libraries: `math`, `text`, `random`, `file`, `time`, `system`.
- Data types: int, float, string, bool, none, array `<…>`, dict `<key: value>`.
- VS Code extension: syntax highlighting, snippets, run current file, syntax check.
- 8 examples and 5 regression tests.

## [1.0] - 2026-12-30

### Added
- The first version of the language: `get`, `hold`, `box`, `craft`, `give`,
  `main.plus`, `when` / `other`, `loop`, `stop` / `skip`, `input`, `output`,
  text literals `//…//`, `|` terminators, `~` comments.
- A Python interpreter with Chinese error messages and line numbers.
