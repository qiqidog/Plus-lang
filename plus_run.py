#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PLUS 2.0 —— 一门自己设计的编程语言（解释器）

用法：
    py plus_run.py 程序.plus            运行
    py plus_run.py --check 程序.plus    只检查语法
    py plus_run.py --version           看版本

设计规则（语言作者：用户本人）
    * 头文件用 get
    * 输入 input(变量)
    * 输出 output 变量
    * 文字用 //两个斜杠// 包起来
    * 所有变量定义、函数定义都必须在 main.plus 之前
    * 函数可以写很多个，但 main.plus 只能有一个
    * 每条指令用 | 收尾
    * 赋值是箭头：名字 <- 值
    * 可恢复变量 / 可恢复数组 / 可恢复函数（默认最近 5 步）
"""

import sys
import os
import math
import random
import time
import copy

VERSION = "2.2"
DEFAULT_DEPTH = 5

DELETED = object()          # 历史里的占位：这一步之前它还不存在


# ============================================================
# 0. 错误
# ============================================================
class PlusError(Exception):
    def __init__(self, msg, line=None, col=None, kind="runtime error"):
        super().__init__(msg)
        self.msg = msg
        self.line = line
        self.col = col
        self.kind = kind

    def __str__(self):
        where = ""
        if self.line:
            where = "line %d" % self.line
            if self.col:
                where += ", col %d" % self.col
            where += " ▸ "
        return where + self.msg


def fail(msg, line=None, col=None):
    raise PlusError(msg, line, col)


# ============================================================
# 1. 值工具
# ============================================================
def clone(v):
    if isinstance(v, list):
        return [clone(x) for x in v]
    if isinstance(v, dict):
        return {k: clone(x) for k, x in v.items()}
    return v


def is_mutable(v):
    return isinstance(v, (list, dict))


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


# 类型词：写在 hold / box 后面，用来限定这个变量只能装什么（英文为准，中文可当别名）
TYPE_WORDS = {
    "int": "int", "whole": "int",
    "float": "float", "double": "float", "decimal": "float",
    "bool": "bool", "boolean": "bool",
}


def coerce(value, typ, name, line=None):
    """Check and convert a value for a declared type; typ None means untyped."""
    if typ is None:
        return value
    if typ == "int":
        if isinstance(value, bool):
            fail("int variable %s cannot hold a bool (%s)" % (name, show(value)), line)
        if isinstance(value, int):
            return value
        if isinstance(value, float):
            if value == value and value == int(value) and abs(value) < 1e16:
                return int(value)
            fail("int variable %s only accepts whole numbers, not %s "
                 "(declare it as: box float %s <- ...)" % (name, show(value), name), line)
        fail("int variable %s only accepts int, got %s (%s)" % (name, type_name(value), lit(value)), line)
    if typ == "float":
        if isinstance(value, bool):
            fail("float variable %s cannot hold a bool (%s)" % (name, show(value)), line)
        if is_num(value):
            return float(value)
        fail("float variable %s only accepts numbers, got %s (%s)" % (name, type_name(value), lit(value)), line)
    if typ == "bool":
        if isinstance(value, bool):
            return value
        fail("bool variable %s only accepts true or false, got %s (%s)" % (name, type_name(value), lit(value)), line)
    return value


def type_name(v):
    if v is None:
        return "none"
    if isinstance(v, bool):
        return "bool"
    if isinstance(v, int):
        return "int"
    if isinstance(v, float):
        return "float"
    if isinstance(v, str):
        return "string"
    if isinstance(v, list):
        return "array"
    if isinstance(v, dict):
        return "dict"
    return "unknown"


def show(v):
    """Display form used by output."""
    if v is None:
        return "none"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        if v != v:
            return "nan"
        if v == int(v) and abs(v) < 1e16:
            return str(int(v))
        return repr(v)
    if isinstance(v, str):
        return v
    if isinstance(v, list):
        return "<" + ", ".join(lit(x) for x in v) + ">"
    if isinstance(v, dict):
        return "<" + ", ".join("%s: %s" % (lit(k), lit(x)) for k, x in v.items()) + ">"
    return str(v)


def lit(v):
    """Literal form used inside arrays and dicts (text keeps its // marks)."""
    if isinstance(v, str):
        return "//" + v + "//"
    return show(v)


def truthy(v):
    if v is None:
        return False
    if isinstance(v, bool):
        return v
    if isinstance(v, (int, float)):
        return v != 0
    if isinstance(v, str):
        return len(v) > 0
    if isinstance(v, (list, dict)):
        return len(v) > 0
    return True


def same(a, b):
    if a is DELETED or b is DELETED:
        return a is b
    if type(a) is not type(b):
        if is_num(a) and is_num(b):
            return a == b
        return False
    if isinstance(a, (list, dict)):
        return a == b
    return a == b


# ============================================================
# 2. 词法
# ============================================================
TWO_OPS = ("<-", "==", "!=", "<=", ">=", "**")
ONE_OPS = "+-*/%<>"
PUNCT = "(){},[]:|"


def tokenize(src):
    toks = []
    i, n, line, col0 = 0, len(src), 1, 0
    while i < n:
        c = src[i]
        if c == "\n":
            line += 1
            i += 1
            col0 = i
            continue
        if c in " \t\r":
            i += 1
            continue
        col = i - col0 + 1
        # 注释 ~ 到行尾
        if c == "~":
            while i < n and src[i] != "\n":
                i += 1
            continue
        # 文字 //...//
        if src.startswith("//", i):
            start_line, start_col = line, col
            i += 2
            buf = []
            while i < n and not src.startswith("//", i):
                ch = src[i]
                if ch == "\\" and i + 1 < n:
                    nxt = src[i + 1]
                    buf.append({"n": "\n", "t": "\t", "/": "/", "\\": "\\"}.get(nxt, nxt))
                    i += 2
                    continue
                if ch == "\n":
                    line += 1
                    col0 = i
                buf.append(ch)
                i += 1
            if i >= n:
                fail("this text has no closing // (wrap text in two slashes)", start_line, start_col)
            i += 2
            toks.append(("str", "".join(buf), start_line))
            continue
        # 数字
        if c.isdigit():
            j = i
            while j < n and src[j].isdigit():
                j += 1
            if j < n and src[j] == "." and j + 1 < n and src[j + 1].isdigit():
                j += 1
                while j < n and src[j].isdigit():
                    j += 1
            text = src[i:j]
            toks.append(("num", float(text) if "." in text else int(text), line))
            i = j
            continue
        # 名字
        if c.isalpha() or c == "_":
            j = i
            while j < n and (src[j].isalnum() or src[j] in "_."):
                j += 1
            toks.append(("id", src[i:j], line))
            i = j
            continue
        if src[i:i + 2] in TWO_OPS:
            toks.append(("op", src[i:i + 2], line))
            i += 2
            continue
        if c in ONE_OPS:
            toks.append(("op", c, line))
            i += 1
            continue
        if c in PUNCT or c == "{":
            toks.append(("p", c, line))
            i += 1
            continue
        fail("unknown symbol: %s" % c, line, col)
    toks.append(("eof", None, line))
    return toks


# ============================================================
# 3. 语法树
# ============================================================
class Parser:
    def __init__(self, toks):
        self.t = toks
        self.p = 0
        self.coll = 0          # 在 <...> 里面时，> 是收尾符号，不是大于号

    def peek(self, k=0):
        return self.t[min(self.p + k, len(self.t) - 1)]

    def adv(self):
        tok = self.t[self.p]
        if self.p < len(self.t) - 1:
            self.p += 1
        return tok

    def is_(self, kind, val=None, k=0):
        tk = self.peek(k)
        return tk[0] == kind and (val is None or tk[1] == val)

    def want(self, kind, val=None, msg="syntax error"):
        if not self.is_(kind, val):
            tk = self.peek()
            got = "end of file" if tk[0] == "eof" else '"%s"' % (tk[1],)
            fail("%s (got %s here)" % (msg, got), tk[2])
        return self.adv()

    def take_type(self):
        """Optional type word after hold / box: int / float / bool."""
        if self.is_("id") and self.peek()[1] in TYPE_WORDS and self.peek(1)[0] == "id":
            return TYPE_WORDS[self.adv()[1]]
        return None

    # ---------- 程序 ----------
    def parse_program(self):
        defs = []
        main = None
        while not self.is_("eof"):
            tk = self.peek()
            line = tk[2]
            if tk[0] == "id" and tk[1] in ("get", "hold", "craft", "safe", "backup"):
                defs.append(self.parse_def())
            elif tk[0] == "id" and tk[1] == "main.plus":
                if main is not None:
                    fail("main.plus can only appear once (it is the single entry point)", line)
                self.adv()
                main = ("main", self.parse_block(), line)
                if not self.is_("eof"):
                    nxt = self.peek()
                    if nxt[0] == "id" and nxt[1] == "main.plus":
                        fail("main.plus can only appear once (it is the single entry point)", nxt[2])
                    fail("main.plus must be the last thing in the file", nxt[2])
            else:
                fail("above main.plus is the definition area (get / hold / backup / craft / safe craft); "
                     "put real instructions inside main.plus", line)
        if main is None:
            fail("missing main.plus (every PLUS program needs exactly one)")
        return defs, main

    def parse_def(self):
        tk = self.adv()
        w, line = tk[1], tk[2]
        if w == "get":
            name = self.want("id", None, "get needs a library name, e.g. get math")
            self.want("p", "|", "get needs | at the end of the line")
            return ("get", name[1], line)
        if w == "backup":
            n = self.want("num", None, "backup needs a number, e.g. backup 5")
            self.want("p", "|", "backup needs | at the end of the line")
            return ("backup", int(n[1]), line)
        if w == "hold":
            typ = self.take_type()
            name = self.want("id", None, "hold needs a variable name")
            self.want("op", "<-", "define a variable like: hold name <- value")
            val = self.parse_expr()
            self.want("p", "|", "hold needs | at the end of the line")
            return ("hold", name[1], val, line, typ)
        safe = False
        if w == "safe":
            if not self.is_("id", "craft"):
                fail("safe must be followed by craft: safe craft name(args)", line)
            self.adv()
            safe = True
            tk = self.peek()
        name = self.want("id", None, "craft needs a function name")
        self.want("p", "(", "the function name needs parentheses, e.g. craft area(r)")
        params = []
        if not self.is_("p", ")"):
            while True:
                params.append(self.want("id", None, "only parameter names go inside the parentheses")[1])
                if self.is_("p", ","):
                    self.adv()
                    continue
                break
        self.want("p", ")", "missing ) after the parameters")
        body = self.parse_block()
        return ("craft", name[1], params, body, safe, line)

    def parse_block(self):
        line = self.peek()[2]
        self.want("p", "{", "expected { here")
        stmts = []
        while not self.is_("p", "}"):
            if self.is_("eof"):
                fail("this brace is never closed (missing })", line)
            stmts.append(self.parse_stmt())
        self.want("p", "}")
        return stmts

    # ---------- 语句 ----------
    def parse_stmt(self):
        tk = self.peek()
        line = tk[2]
        if tk[0] != "id":
            got = "end of file" if tk[0] == "eof" else '"%s"' % (tk[1],)
            fail("expected an instruction, found %s" % got, line)
        w = tk[1]

        if w in ("hold", "backup", "get", "craft", "safe"):
            fail('"%s" can only appear in the definition area above main.plus; inside main.plus or a block use box for variables' % w, line)

        if w == "output":
            self.adv()
            parts = []
            while not self.is_("p", "|"):
                if self.is_("eof"):
                    fail("output needs | at the end of the line", line)
                if self.is_("p", "}"):
                    fail("output needs | (every instruction ends with |)", line)
                parts.append(self.parse_expr())
            self.adv()
            return ("output", parts, line)

        if w == "input":
            self.adv()
            if self.is_("p", "("):
                self.adv()
                name = self.want("id", None, "input needs a variable name inside the parentheses")
                self.want("p", ")", "missing ) after input")
            else:
                name = self.want("id", None, "input needs the variable to store into, e.g. input(age)")
            self.want("p", "|", "input needs | at the end of the line")
            return ("input", name[1], line)

        if w == "box":
            self.adv()
            typ = self.take_type()
            name = self.want("id", None, "box needs a variable name")
            self.want("op", "<-", "define a variable like: box name <- value")
            val = self.parse_expr()
            self.want("p", "|", "box needs | at the end of the line")
            return ("box", name[1], val, line, typ)

        if w == "when":
            self.adv()
            self.want("p", "(", "when needs parentheses with the condition inside")
            cond = self.parse_expr()
            self.want("p", ")", "missing ) after the condition")
            then_body = self.parse_block()
            else_body = None
            if self.is_("id", "other"):
                self.adv()
                if self.is_("id", "when"):
                    else_body = [self.parse_stmt()]
                else:
                    else_body = self.parse_block()
            return ("when", cond, then_body, else_body, line)

        if w == "loop":
            self.adv()
            if self.is_("p", "("):
                self.adv()
                cond = self.parse_expr()
                self.want("p", ")", "missing ) after the condition")
                body = self.parse_block()
                return ("loop", cond, body, line)
            if self.is_("id") and self.is_("id", "in", 1):
                var = self.adv()[1]
                self.adv()
                seq = self.parse_expr()
                body = self.parse_block()
                return ("forin", var, seq, body, line)
            cnt = self.parse_expr()
            if not self.is_("id", "times"):
                fail("after loop write: (condition) / N times / item in array", line)
            self.adv()
            body = self.parse_block()
            return ("times", cnt, body, line)

        if w == "give":
            self.adv()
            if self.is_("p", "|"):
                self.adv()
                return ("give", None, line)
            val = self.parse_expr()
            self.want("p", "|", "give needs | at the end of the line")
            return ("give", val, line)

        if w == "stop":
            self.adv()
            self.want("p", "|", "stop needs |")
            return ("stop", line)

        if w == "skip":
            self.adv()
            self.want("p", "|", "skip needs |")
            return ("skip", line)

        if w == "crash":
            self.adv()
            val = self.parse_expr()
            self.want("p", "|", "crash needs | at the end of the line")
            return ("crash", val, line)

        if w == "attempt":
            self.adv()
            body = self.parse_block()
            if not self.is_("id", "rescue"):
                fail("attempt must be followed by rescue name { ... } to catch the error", line)
            self.adv()
            name = self.want("id", None, "rescue needs a variable name to hold the error text")
            handler = self.parse_block()
            return ("attempt", body, name[1], handler, line)

        if w == "recover":
            self.adv()
            if self.is_("id", "all"):
                self.adv()
                target, is_all = "all", 0
            else:
                t = self.want("id", None, "recover needs a variable, array, function name, or all")
                target, is_all = t[1], 1
            steps = None
            if self.is_("num"):
                steps = int(self.adv()[1])
            elif self.is_("id", "all"):
                self.adv()
                steps = "all"
            self.want("p", "|", "recover needs | at the end of the line")
            return ("recover", target, steps, line)

        if w == "trail":
            self.adv()
            name = self.want("id", None, "trail needs a variable or function name")
            self.want("p", "|", "trail needs | at the end of the line")
            return ("trail", name[1], line)

        # 赋值 / 调用
        self.adv()
        target = ("var", w, line)
        while self.is_("p", "["):
            self.adv()
            idx = self.parse_expr()
            self.want("p", "]", "missing ] after the index")
            target = ("index", target, idx, line)
        if self.is_("op", "<-"):
            self.adv()
            val = self.parse_expr()
            self.want("p", "|", "this instruction needs | at the end")
            return ("assign", target, val, line)
        if self.is_("p", "("):
            if target[0] != "var":
                fail("call a function by writing its name(args)", line)
            args = self.parse_args()
            self.want("p", "|", "this instruction needs | at the end")
            return ("callst", ("call", w, args, line), line)
        fail('after "%s" you need <- to assign, or ( to call a function' % w, line)

    def parse_args(self):
        self.want("p", "(")
        args = []
        if not self.is_("p", ")"):
            while True:
                args.append(self.parse_expr())
                if self.is_("p", ","):
                    self.adv()
                    continue
                break
        self.want("p", ")", "missing ) after the function arguments")
        return args

    # ---------- 表达式 ----------
    def parse_expr(self):
        return self.parse_or()

    def parse_or(self):
        left = self.parse_and()
        while self.is_("id", "or"):
            line = self.adv()[2]
            left = ("bin", "or", left, self.parse_and(), line)
        return left

    def parse_and(self):
        left = self.parse_not()
        while self.is_("id", "and"):
            line = self.adv()[2]
            left = ("bin", "and", left, self.parse_not(), line)
        return left

    def parse_not(self):
        if self.is_("id", "not"):
            line = self.adv()[2]
            return ("un", "not", self.parse_not(), line)
        return self.parse_cmp()

    def parse_cmp(self):
        left = self.parse_add()
        while True:
            tk = self.peek()
            if tk[0] == "op" and tk[1] == ">" and self.coll > 0:
                return left
            if tk[0] == "op" and tk[1] in ("==", "!=", "<", ">", "<=", ">="):
                self.adv()
                left = ("bin", tk[1], left, self.parse_add(), tk[2])
                continue
            if tk[0] == "id" and tk[1] == "in":
                self.adv()
                left = ("bin", "in", left, self.parse_add(), tk[2])
                continue
            return left

    def parse_add(self):
        left = self.parse_mul()
        while True:
            tk = self.peek()
            if tk[0] == "op" and tk[1] in ("+", "-"):
                self.adv()
                left = ("bin", tk[1], left, self.parse_mul(), tk[2])
                continue
            return left

    def parse_mul(self):
        left = self.parse_unary()
        while True:
            tk = self.peek()
            if tk[0] == "op" and tk[1] in ("*", "/", "%", "**"):
                self.adv()
                left = ("bin", tk[1], left, self.parse_unary(), tk[2])
                continue
            return left

    def parse_unary(self):
        if self.is_("op", "-"):
            line = self.adv()[2]
            return ("un", "-", self.parse_unary(), line)
        if self.is_("op", "+"):
            self.adv()
            return self.parse_unary()
        return self.parse_postfix()

    def parse_postfix(self):
        node = self.parse_primary()
        while self.is_("p", "["):
            line = self.peek()[2]
            self.adv()
            idx = self.parse_expr()
            self.want("p", "]", "missing ] after the index")
            node = ("index", node, idx, line)
        return node

    def parse_primary(self):
        tk = self.peek()
        if tk[0] == "num":
            self.adv()
            return ("num", tk[1], tk[2])
        if tk[0] == "str":
            self.adv()
            return ("str", tk[1], tk[2])
        if tk[0] == "op" and tk[1] == "<":
            return self.parse_collection()
        if tk[0] == "id":
            w = tk[1]
            self.adv()
            if w == "true":
                return ("num", True, tk[2])
            if w == "false":
                return ("num", False, tk[2])
            if w == "none":
                return ("none", None, tk[2])
            if self.is_("p", "("):
                args = self.parse_args()
                return ("call", w, args, tk[2])
            return ("var", w, tk[2])
        if tk[0] == "p" and tk[1] == "(":
            self.adv()
            e = self.parse_expr()
            self.want("p", ")", "these parentheses are never closed")
            return e
        got = "end of file" if tk[0] == "eof" else '"%s"' % (tk[1],)
        fail("expected a value, found %s" % got, tk[2])

    def parse_collection(self):
        line = self.want("op", "<")[2]
        self.coll += 1
        try:
            # 空 <>
            if self.is_("op", ">"):
                self.adv()
                return ("list", [], line)
            first = self.parse_expr()
            if self.is_("p", ":"):
                self.adv()
                val = self.parse_expr()
                items = [(first, val)]
                while self.is_("p", ","):
                    self.adv()
                    if self.is_("op", ">"):
                        break
                    k = self.parse_expr()
                    self.want("p", ":", "each dict entry looks like key: value")
                    v = self.parse_expr()
                    items.append((k, v))
                self.want("op", ">", "dict is never closed (missing >)")
                return ("dict", items, line)
            items = [first]
            while self.is_("p", ","):
                self.adv()
                if self.is_("op", ">"):
                    break
                items.append(self.parse_expr())
            self.want("op", ">", "array is never closed (missing >)")
            return ("list", items, line)
        finally:
            self.coll -= 1


# ============================================================
# 4. 作用域
# ============================================================
class Frame:
    def __init__(self, parent=None, name=""):
        self.vars = {}
        self.hist = {}
        self.types = {}
        self.parent = parent
        self.name = name

    def find(self, name):
        fr = self
        while fr is not None:
            if name in fr.vars:
                return fr
            fr = fr.parent
        return None


class ReturnSig(Exception):
    def __init__(self, value):
        self.value = value


class StopSig(Exception):
    def __init__(self, line=None):
        self.line = line


class SkipSig(Exception):
    def __init__(self, line=None):
        self.line = line


# ============================================================
# 5. 内置库
# ============================================================
def need_num(v, who):
    if isinstance(v, bool):
        return 1 if v else 0
    if is_num(v):
        return v
    fail("%s needs a number, got %s (%s)" % (who, type_name(v), lit(v)))


def need_int(v, who):
    n = need_num(v, who)
    if isinstance(n, float):
        if n != int(n):
            fail("%s needs an int, got float %s" % (who, show(n)))
        return int(n)
    return int(n)


def need_list(v, who):
    if not isinstance(v, list):
        fail("%s needs an array, got %s (%s)" % (who, type_name(v), lit(v)))
    return v


def need_dict(v, who):
    if not isinstance(v, dict):
        fail("%s needs a dict, got %s (%s)" % (who, type_name(v), lit(v)))
    return v


def idx_of(container, i, who):
    i = need_int(i, who)
    n = len(container)
    if i < 0:
        i += n
    if i < 0 or i >= n:
        fail("%s index %s is out of range (%d items)" % (who, i, n))
    return i


def b_length(x):
    if isinstance(x, (str, list, dict)):
        return len(x)
    fail("length works on string, array, dict only, got %s" % type_name(x))


def b_type(x):
    return type_name(x)


def b_tostring(x):
    return show(x)


def b_tonumber(x):
    if is_num(x):
        return x
    if isinstance(x, bool):
        return 1 if x else 0
    if isinstance(x, str):
        t = x.strip()
        try:
            if "." in t:
                return float(t)
            return int(t)
        except ValueError:
            fail('tonumber cannot turn "%s" into a number' % x)
    fail("tonumber needs string or number, got %s" % type_name(x))


def b_push(a, v):
    need_list(a, "push").append(v)
    return a


def b_pop(a):
    need_list(a, "pop")
    if not a:
        fail("pop on an empty array")
    return a.pop()


def b_at(a, i):
    if isinstance(a, dict):
        k = show(i) if not isinstance(i, str) else i
        if k not in a:
            fail('no such key in dict: "%s"' % str(k))
        return a[k]
    if isinstance(a, (list, str)):
        return a[idx_of(a, i, "at")]
    fail("at needs array, dict or string, got %s" % type_name(a))


def b_set(a, i, v):
    if isinstance(a, dict):
        k = show(i) if not isinstance(i, str) else i
        a[k] = v
        return a
    if isinstance(a, list):
        a[idx_of(a, i, "set")] = v
        return a
    fail("set needs array or dict, got %s" % type_name(a))


def b_keys(d):
    need_dict(d, "keys")
    return list(d.keys())


def b_has(c, x):
    if isinstance(c, dict):
        k = show(x) if not isinstance(x, str) else x
        return k in c
    if isinstance(c, (list, str)):
        return x in c
    fail("has needs array, dict or string, got %s" % type_name(c))


def b_del(c, i):
    if isinstance(c, dict):
        k = show(i) if not isinstance(i, str) else i
        if k not in c:
            fail('no such key in dict: "%s"' % str(k))
        del c[k]
        return None
    if isinstance(c, list):
        return c.pop(idx_of(c, i, "del"))
    fail("del needs array or dict")


def b_sort(a):
    need_list(a, "sort")
    try:
        a.sort(key=lambda x: (type_name(x), x if not isinstance(x, (list, dict)) else len(x)))
    except TypeError:
        fail("sort cannot order this array (mixed types)")
    return a


def b_reverse(a):
    need_list(a, "reverse")
    a.reverse()
    return a


def b_join(a, sep):
    need_list(a, "join")
    return str(sep).join(show(x) for x in a)


def b_sum(a):
    need_list(a, "sum")
    t = 0
    for x in a:
        t = t + need_num(x, "sum")
    return t


# text
def b_upper(s):
    return str(s).upper()


def b_lower(s):
    return str(s).lower()


def b_split(s, sep=None):
    s = str(s)
    if sep is None or sep == "":
        return s.split()
    return s.split(str(sep))


def b_find(s, part, start=0):
    return str(s).find(str(part), int(start))


def b_replace(s, a, b):
    return str(s).replace(str(a), str(b))


def b_trim(s):
    return str(s).strip()


def b_substr(s, a, n=None):
    s = str(s)
    a = int(need_num(a, "substr"))
    if a < 0:
        a = max(0, len(s) + a)
    if n is None:
        return s[a:]
    return s[a:a + int(need_num(n, "substr"))]


def b_contains(s, part):
    return str(part) in str(s)


def b_repeat(s, n):
    return str(s) * int(need_num(n, "repeat"))


def b_starts(s, p):
    return str(s).startswith(str(p))


def b_ends(s, p):
    return str(s).endswith(str(p))


# math
def b_round(x, n=0):
    if n:
        return round(float(need_num(x, "round")), need_int(n, "round"))
    v = need_num(x, "round")
    return math.floor(v + 0.5) if v >= 0 else math.ceil(v - 0.5)


def b_abs(x):
    return abs(need_num(x, "abs"))


def b_floor(x):
    return math.floor(need_num(x, "floor"))


def b_ceil(x):
    return math.ceil(need_num(x, "ceil"))


def b_sqrt(x):
    v = need_num(x, "sqrt")
    if v < 0:
        fail("sqrt of a negative number")
    return math.sqrt(v)


def b_power(a, b):
    return need_num(a, "power") ** need_num(b, "power")


def b_max(*a):
    if not a:
        fail("max needs at least one argument")
    return max(need_num(x, "max") for x in a)


def b_min(*a):
    if not a:
        fail("min needs at least one argument")
    return min(need_num(x, "min") for x in a)


def b_sin(x):
    return math.sin(need_num(x, "sin"))


def b_cos(x):
    return math.cos(need_num(x, "cos"))


def b_tan(x):
    return math.tan(need_num(x, "tan"))


# random / time / system
def b_choice(a):
    need_list(a, "choice")
    if not a:
        fail("choice on an empty array")
    return random.choice(a)


def b_now():
    return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())


def b_sleep(x):
    t = float(need_num(x, "sleep"))
    if t < 0:
        fail("sleep cannot be negative")
    time.sleep(min(t, 10))
    return None


LIBS = {
    "math": {
        "abs": b_abs, "round": b_round, "floor": b_floor, "ceil": b_ceil,
        "sqrt": b_sqrt, "power": b_power, "max": b_max, "min": b_min,
        "sin": b_sin, "cos": b_cos, "tan": b_tan,
        "pi": math.pi, "e": math.e,
    },
    "random": {"random": lambda: random.random(), "randint": lambda a, b: random.randint(need_int(a, "randint"), need_int(b, "randint")),
               "choice": b_choice},
    "text": {
        "upper": b_upper, "lower": b_lower, "split": b_split, "find": b_find,
        "replace": b_replace, "trim": b_trim, "substr": b_substr,
        "contains": b_contains, "repeat": b_repeat,
        "starts": b_starts, "ends": b_ends,
    },
}

# 核心函数：不用 get，永远可用
CORE = {
    "length": b_length, "size": b_length,
    "type": b_type,
    "tostring": b_tostring, "tonumber": b_tonumber,
    "push": b_push, "pop": b_pop, "at": b_at, "set": b_set,
    "keys": b_keys, "has": b_has, "del": b_del,
    "sort": b_sort, "reverse": b_reverse, "join": b_join, "sum": b_sum,
}


def b_exit(code=0):
    raise SystemExit(int(need_num(code, "exit")))


LIBS["time"] = {"now": b_now, "sleep": b_sleep}


# ============================================================
# 6. 解释器
# ============================================================
class Interp:
    def __init__(self, defs, main, script_dir=".", argv=None, out=None):
        self.defs = defs
        self.main = main
        self.script_dir = script_dir
        self.argv = argv or []
        self.out = out or sys.stdout
        self.g = Frame(None, "global")
        self.g.vars.update(CORE)
        self.active = [self.g]
        self.funcs = {}
        self.depth = DEFAULT_DEPTH
        self.global_log = []
        self.safe_log = {}
        self.callstack = []
        self.suppress = 0

    # ---------- 输出 ----------
    def write(self, text):
        self.out.write(text + "\n")

    # ---------- 准备 ----------
    def prepare(self):
        for d in self.defs:
            line = d[-1] if isinstance(d[-1], int) else None
            try:
                k = d[0]
                if k == "get":
                    _, name, line = d
                    if name == "system":
                        self.g.vars["args"] = lambda: list(self.argv)
                        self.g.vars["exit"] = b_exit
                        self.g.vars["version"] = VERSION
                    elif name == "file":
                        self.g.vars["read"] = self.b_read
                        self.g.vars["write"] = self.b_write
                        self.g.vars["append"] = self.b_append
                        self.g.vars["exists"] = self.b_exists
                    elif name in LIBS:
                        for key, val in LIBS[name].items():
                            self.g.vars[key] = val
                    else:
                        fail("no such library: %s (available: file, math, random, system, text, time)" % name, line)
                elif k == "backup":
                    _, n, line = d
                    if n < 1:
                        fail("backup needs at least 1 step", line)
                    if n > 50:
                        fail("backup is limited to 50 steps (more would eat all memory)", line)
                    self.depth = n
                elif k == "hold":
                    _, name, expr, line, typ = d
                    self.g.vars[name] = coerce(self.eval(expr, self.g), typ, name, line)
                    if typ:
                        self.g.types[name] = typ
                elif k == "craft":
                    _, name, params, body, safe, line = d
                    if name in self.funcs:
                        fail("function %s is already defined" % name, line)
                    self.funcs[name] = (params, body, safe)
                    self.safe_log.setdefault(name, [])
            except PlusError as e:
                if e.line is None:
                    e.line = line
                raise

    # ---------- 状态快照 ----------
    def snapshot(self):
        frames = list(self.active)
        entries = []
        for i, fr in enumerate(frames):
            for name, v in fr.vars.items():
                if callable(v):
                    continue          # 内置函数不会变，不用记账
                entries.append((i, fr, name, v, clone(v) if is_mutable(v) else v))
        return frames, entries

    def commit(self, frames, entries):
        if self.suppress:
            return
        changed = False
        seen = set()
        for i, fr, name, vold_ref, vold in entries:
            seen.add((i, name))
            if name not in fr.vars:
                changed = True
                self.push_hist(fr, name, vold)
                continue
            vnew = fr.vars[name]
            if not same(vold, vnew) or type(vold) is not type(vnew):
                changed = True
                self.push_hist(fr, name, vold)
        for i, fr in enumerate(frames):
            for nm in list(fr.vars.keys()):
                if (i, nm) not in seen:
                    changed = True
        if changed and not self.suppress:
            self.global_log.append(
                (frames, [(fr, name, vold) for i, fr, name, _, vold in entries])
            )
            while len(self.global_log) > self.depth:
                self.global_log.pop(0)

    def push_hist(self, fr, name, vold):
        if self.suppress:
            return
        h = fr.hist.setdefault(name, [])
        h.append(clone(vold) if is_mutable(vold) else vold)
        while len(h) > self.depth:
            h.pop(0)

    # ---------- 执行 ----------
    def run(self):
        self.prepare()
        _, body, _ = self.main
        try:
            self.exec_block(body, Frame(self.g, "main"))
        except ReturnSig:
            fail("give is not allowed in main.plus (nowhere to return to)")
        except StopSig as e:
            fail("stop outside a loop", e.line)
        except SkipSig as e:
            fail("skip outside a loop", e.line)

    def exec_block(self, stmts, frame):
        self.active.append(frame)
        try:
            for s in stmts:
                self.exec_stmt(s, frame)
        finally:
            self.active.pop()

    # ---------- 文件 ----------
    def full_path(self, p):
        p = str(p)
        if os.path.isabs(p):
            return p
        return os.path.join(self.script_dir, p)

    def b_read(self, path):
        p = self.full_path(path)
        try:
            with open(p, "r", encoding="utf-8-sig") as f:
                return f.read()
        except OSError:
            fail("cannot read file: %s (wrong path?)" % p)

    def b_write(self, path, text):
        p = self.full_path(path)
        try:
            with open(p, "w", encoding="utf-8") as f:
                f.write(show(text))
        except OSError:
            fail("cannot write file: %s" % p)
        return None

    def b_append(self, path, text):
        p = self.full_path(path)
        try:
            with open(p, "a", encoding="utf-8") as f:
                f.write(show(text))
        except OSError:
            fail("cannot write file: %s" % p)
        return None

    def b_exists(self, path):
        return os.path.exists(self.full_path(path))

    def exec_stmt(self, s, frame):
        kind = s[0]
        if kind in ("recover", "trail", "stop", "skip"):
            self._exec(s, frame)
            return
        frames, entries = self.snapshot()
        try:
            self._exec(s, frame)
        except ReturnSig:
            self.commit(frames, entries)
            raise
        except (StopSig, SkipSig):
            self.commit(frames, entries)
            raise
        except PlusError as e:
            self.commit(frames, entries)
            if e.line is None:
                e.line = s[-1] if isinstance(s[-1], int) else None
            raise
        self.commit(frames, entries)

    def _exec(self, s, frame):
        kind = s[0]
        if kind == "output":
            self.write("".join(show(self.eval(e, frame)) for e in s[1]))
            return
        if kind == "input":
            name = s[1]
            try:
                text = sys.stdin.readline()
            except (EOFError, KeyboardInterrupt):
                text = ""
            if text == "":
                fail("input has nothing left to read (feed more lines)", s[2])
            text = text.rstrip("\r\n")
            v = text.strip()
            if v.lstrip("-").isdigit():
                v = int(v)
            else:
                try:
                    v = float(v)
                except ValueError:
                    pass
            self.store(name, v, frame, s[2])
            return
        if kind == "box":
            name, typ = s[1], s[4]
            frame.vars[name] = coerce(self.eval(s[2], frame), typ, name, s[3])
            if typ:
                frame.types[name] = typ
            return
        if kind == "assign":
            self.assign(s[1], self.eval(s[2], frame), frame)
            return
        if kind == "when":
            if truthy(self.eval(s[1], frame)):
                self.exec_block(s[2], Frame(frame, "when"))
            elif s[3]:
                self.exec_block(s[3], Frame(frame, "other"))
            return
        if kind == "loop":
            guard = 0
            while truthy(self.eval(s[1], frame)):
                guard += 1
                if guard > 5000000:
                    fail("loop ran too many times (over 5,000,000); did you forget to change the condition?", s[3])
                try:
                    self.exec_block(s[2], Frame(frame, "loop"))
                except StopSig:
                    break
                except SkipSig:
                    continue
            return
        if kind == "times":
            cnt = need_int(self.eval(s[1], frame), "loop ... times")
            if cnt < 0:
                fail("times cannot be negative", s[3])
            for _ in range(cnt):
                try:
                    self.exec_block(s[2], Frame(frame, "loop"))
                except StopSig:
                    break
                except SkipSig:
                    continue
            return
        if kind == "forin":
            seq = self.eval(s[2], frame)
            if isinstance(seq, dict):
                items = list(seq.keys())
            elif isinstance(seq, (list, str)):
                items = list(seq)
            else:
                fail("loop ... in needs an array, dict or string, got %s" % type_name(seq), s[4])
            for item in items:
                fr = Frame(frame, "forin")
                fr.vars[s[1]] = item
                try:
                    self.exec_block(s[3], fr)
                except StopSig:
                    break
                except SkipSig:
                    continue
            return
        if kind == "give":
            raise ReturnSig(None if s[1] is None else self.eval(s[1], frame))
        if kind == "stop":
            raise StopSig(s[1])
        if kind == "skip":
            raise SkipSig(s[1])
        if kind == "crash":
            raise PlusError(show(self.eval(s[1], frame)), s[2], kind="crash")
        if kind == "attempt":
            try:
                self.exec_block(s[1], Frame(frame, "attempt"))
            except PlusError as e:
                fr = Frame(frame, "rescue")
                fr.vars[s[2]] = str(e)
                self.exec_block(s[3], fr)
            return
        if kind == "callst":
            self.eval(s[1], frame)
            return
        if kind == "recover":
            self.do_recover(s[1], s[2], s[3])
            return
        if kind == "trail":
            self.do_trail(s[1])
            return
        fail("unknown instruction: %s" % kind)

    # ---------- 赋值 ----------
    def store(self, name, value, frame, line=None):
        fr = frame.find(name)
        if fr is None:
            frame.vars[name] = value
        else:
            fr.vars[name] = coerce(value, fr.types.get(name), name, line)

    def assign(self, target, value, frame):
        if target[0] == "var":
            name = target[1]
            fr = frame.find(name)
            if fr is None:
                fail("variable %s is not defined (use hold or box the first time)" % name, target[2])
            fr.vars[name] = coerce(value, fr.types.get(name), name, target[2])
            return
        # index
        _, base, idx_node, line = target
        container = self.eval(base, frame)
        idx = self.eval(idx_node, frame)
        if isinstance(container, dict):
            k = show(idx) if not isinstance(idx, str) else idx
            container[k] = value
            return
        if isinstance(container, list):
            container[idx_of(container, idx, "index")] = value
            return
        fail("only array and dict accept [] assignment", line)

    # ---------- 求值 ----------
    def eval(self, e, frame):
        kind = e[0]
        if kind == "num" or kind == "str":
            return e[1]
        if kind == "none":
            return None
        if kind == "var":
            name, line = e[1], e[2]
            fr = frame.find(name)
            if fr is None:
                hint = ""
                if name in ("push", "pop", "length", "keys", "upper", "sqrt", "read", "now"):
                    hint = " (this is a built-in, no get needed; check the spelling)"
                else:
                    hint = " (did you forget to define it, or to get its library?)"
                fail("variable %s is not defined%s" % (name, hint), line)
            return fr.vars[name]
        if kind == "list":
            return [self.eval(x, frame) for x in e[1]]
        if kind == "dict":
            d = {}
            for k, v in e[1]:
                kk = self.eval(k, frame)
                key = show(kk) if not isinstance(kk, str) else kk
                d[key] = self.eval(v, frame)
            return d
        if kind == "index":
            _, base, idx_node, line = e
            container = self.eval(base, frame)
            idx = self.eval(idx_node, frame)
            if isinstance(container, dict):
                k = show(idx) if not isinstance(idx, str) else idx
                if k not in container:
                    fail('no such key in dict: "%s"' % str(k), line)
                return container[k]
            if isinstance(container, list):
                return container[idx_of(container, idx, "index")]
            if isinstance(container, str):
                return container[idx_of(container, idx, "index")]
            fail("only array, dict and string support [], got %s" % type_name(container), line)
        if kind == "un":
            v = self.eval(e[2], frame)
            if e[1] == "-":
                return -need_num(v, "minus")
            return not truthy(v)
        if kind == "bin":
            op = e[1]
            if op == "and":
                return truthy(self.eval(e[2], frame)) and truthy(self.eval(e[3], frame))
            if op == "or":
                return truthy(self.eval(e[2], frame)) or truthy(self.eval(e[3], frame))
            a = self.eval(e[2], frame)
            b = self.eval(e[3], frame)
            return self.binop(op, a, b, e[4])
        if kind == "call":
            return self.call(e[1], e[2], frame, e[3])
        fail("unknown expression: %s" % kind)

    def binop(self, op, a, b, line):
        if op == "+":
            if isinstance(a, str) or isinstance(b, str):
                return show(a) + show(b)
            if isinstance(a, list) and isinstance(b, list):
                return a + b
            return need_num(a, "+") + need_num(b, "+")
        if op in ("-", "*", "/", "%", "**"):
            if op == "*" and isinstance(a, str) and is_num(b):
                return a * int(need_num(b, "*"))
            if op == "*" and isinstance(b, str) and is_num(a):
                return b * int(need_num(a, "*"))
            x, y = need_num(a, op), need_num(b, op)
            if op == "-":
                return x - y
            if op == "*":
                return x * y
            if op == "/":
                if y == 0:
                    fail("cannot divide by 0", line)
                return x / y
            if op == "%":
                if y == 0:
                    fail("cannot take a remainder by 0", line)
                return x % y
            try:
                return x ** y
            except OverflowError:
                fail("this power is too large", line)
        if op == "==":
            return same(a, b)
        if op == "!=":
            return not same(a, b)
        if op in ("<", ">", "<=", ">="):
            if isinstance(a, str) and isinstance(b, str):
                x, y = a, b
            else:
                x, y = need_num(a, op), need_num(b, op)
            if op == "<":
                return x < y
            if op == ">":
                return x > y
            if op == "<=":
                return x <= y
            return x >= y
        if op == "in":
            if isinstance(b, dict):
                k = show(a) if not isinstance(a, str) else a
                return k in b
            if isinstance(b, (list, str)):
                return a in b
            fail("in needs an array, dict or string", line)
        fail("unknown operator %s" % op, line)

    # ---------- 调用 ----------
    def call(self, name, arg_nodes, frame, line):
        args = [self.eval(a, frame) for a in arg_nodes]
        if name in self.funcs:
            params, body, safe = self.funcs[name]
            if len(args) != len(params):
                fail("function %s needs %d argument(s), got %d" % (name, len(params), len(args)), line)
            pre = None
            if safe:
                pre = self.snapshot()
            local = Frame(self.g, "function " + name)
            for p, v in zip(params, args):
                local.vars[p] = v
            self.callstack.append((name, line, len(self.active)))
            try:
                self.exec_block(body, local)
                result = None
            except ReturnSig as r:
                result = r.value
            except PlusError as e:
                if not getattr(e, "in_func", False):
                    e.in_func = True
                    e.msg = "in function %s ▸ %s" % (name, e.msg)
                raise
            finally:
                self.callstack.pop()
                if safe and pre is not None:
                    frames, entries = pre
                    clean = [(fr, nm, vold) for i, fr, nm, _, vold in entries]
                    self.safe_log[name].append((frames, clean))
                    while len(self.safe_log[name]) > self.depth:
                        self.safe_log[name].pop(0)
            return result
        fr = frame.find(name)
        if fr is not None:
            f = fr.vars[name]
            if callable(f):
                try:
                    return f(*args)
                except PlusError as err:
                    if err.line is None:
                        err.line = line
                    raise
                except TypeError:
                    fail("function %s got the wrong number of arguments (%d)" % (name, len(args)), line)
                except (ValueError, IndexError) as err:
                    fail("function %s got a bad argument: %s" % (name, err), line)
            fail("%s is a value (%s), not a function" % (name, type_name(f)), line)
        fail("no such function: %s (forgot to get a library?)" % name, line)

    # ---------- 恢复 ----------
    def find_frame(self, name):
        for fr in reversed(self.active):
            if name in fr.vars:
                return fr
        return None

    def do_recover(self, target, steps, line):
        self.suppress += 1
        try:
            if target == "all":
                self.recover_all(1 if steps is None else steps, line)
                return
            fr = self.find_frame(target)
            if fr is not None and fr.hist.get(target):
                n = 999999 if steps == "all" else (1 if steps is None else steps)
                done = 0
                while done < n and fr.hist.get(target):
                    old = fr.hist[target].pop()
                    if old is DELETED:
                        fr.vars.pop(target, None)
                        break
                    fr.vars[target] = clone(old) if is_mutable(old) else old
                    done += 1
                if done == 0 and target not in fr.vars:
                    fail('"%s" is back to the undefined state' % target, line)
                return
            if target in self.safe_log and self.safe_log[target]:
                n = 999999 if steps == "all" else (1 if steps is None else steps)
                for _ in range(n):
                    if not self.safe_log[target]:
                        break
                    frames, entries = self.safe_log[target].pop()
                    self.restore(frames, entries)
                return
            if fr is None and target not in self.safe_log:
                fail("no variable or recoverable function named %s" % target, line)
            fail('"%s" has no steps left to undo' % target, line)
        finally:
            self.suppress -= 1

    def recover_all(self, steps, line):
        n = 1 if steps is None else (999999 if steps == "all" else steps)
        if not self.global_log:
            fail("no operations left to undo (nothing has changed yet)", line)
        for _ in range(n):
            if not self.global_log:
                break
            frames, entries = self.global_log.pop()
            self.restore(frames, entries)

    def restore(self, frames, entries):
        for fr, name, old in entries:
            if old is DELETED:
                fr.vars.pop(name, None)
            else:
                fr.vars[name] = clone(old) if is_mutable(old) else old

    def do_trail(self, name):
        fr = self.find_frame(name)
        if fr is not None:
            n = len(fr.hist.get(name, []))
            if n:
                self.write('"%s" can still go back %d step(s).' % (name, n))
                return
        if name in self.safe_log:
            n = len(self.safe_log[name])
            if n:
                self.write('recoverable function "%s" keeps %d call record(s) to undo.' % (name, n))
                return
            self.write('recoverable function "%s" has no call record to undo.' % name)
            return
        self.write('"%s" has no steps to go back.' % name)


# ============================================================
# 7. 命令行
# ============================================================
def run_source(src, path, argv=None):
    toks = tokenize(src)
    defs, main = Parser(toks).parse_program()
    it = Interp(defs, main, os.path.dirname(os.path.abspath(path)), argv)
    it.run()


def main():
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print("PLUS language %s" % VERSION)
        print("usage: py plus_run.py program.plus")
        print("       py plus_run.py --check program.plus    syntax check only")
        print("      py plus_run.py --version")
        return 0
    if args[0] in ("-v", "--version"):
        print("PLUS %s" % VERSION)
        return 0
    check = False
    if args[0] == "--check":
        check = True
        args = args[1:]
    if not args:
        print("Which .plus file do you want to run?")
        return 2
    path = args[0]
    try:
        with open(path, "r", encoding="utf-8-sig") as f:
            src = f.read()
    except OSError as e:
        print("× cannot open file: %s" % path)
        return 2
    try:
        if check:
            defs, main = Parser(tokenize(src)).parse_program()
            print("OK: %s (%d definitions, main.plus at line %d)"
                  % (path, len(defs), main[2]))
            return 0
        run_source(src, path, args[1:])
    except PlusError as e:
        print()
        print("× %s" % e, file=sys.stderr)
        return 1
    except RecursionError:
        print("× recursion too deep (a function keeps calling itself)", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print()
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())

