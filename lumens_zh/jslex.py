"""Minimal JavaScript lexer: finds string literals and template literals in minified bundles.

Only what the patcher needs: the exact source span of every string literal, the quasis of every template
literal (with the spans of its ``${...}`` expressions), and the significant tokens around them.
"""
import re

_ID = re.compile(r"[A-Za-z_$\u0080-\uffff][\w$\u0080-\uffff]*")
_NUM = re.compile(r"(?:0[xXoObB][\da-fA-F_]+n?|(?:\d[\d_]*\.?[\d_]*|\.\d[\d_]*)(?:[eE][+-]?\d+)?n?)")
_PUNCT = re.compile(r">>>=|\.\.\.|===|!==|\*\*=|<<=|>>=|>>>|\?\?=|&&=|\|\|=|=>|==|!=|<=|>=|&&|\|\||\?\?|\?\.|\+\+|--|"
                    r"\+=|-=|\*=|/=|%=|&=|\|=|\^=|<<|>>|\*\*|[{}()\[\];,<>+\-*/%&|^!~?:=.@#]")
_REGEX_AFTER_KW = {"return", "typeof", "case", "do", "else", "in", "of", "new", "delete", "void", "throw",
                   "instanceof", "yield", "await"}


class Str:
    """A quoted string literal: ``value`` decoded, ``start``/``end`` the span including the quotes."""
    __slots__ = ("start", "end", "value", "quote", "prev", "prev2", "key", "next")

    def __init__(self, start, end, value, quote):
        self.start, self.end, self.value, self.quote = start, end, value, quote
        self.prev = self.prev2 = self.key = self.next = None


class Tpl:
    """A template literal: ``quasis`` (raw text), ``exprs`` (spans of the expressions inside ``${}``)."""
    __slots__ = ("start", "end", "quasis", "exprs", "tagged", "prev", "prev2", "key", "next")

    def __init__(self, start):
        self.start, self.end, self.quasis, self.exprs, self.tagged = start, None, [], [], False
        self.prev = self.prev2 = self.key = self.next = None

    def cooked(self):
        """The quasis with their escapes resolved."""
        return [decode(q) for q in self.quasis]


def decode(raw):
    out, i = [], 0
    while i < len(raw):
        c = raw[i]
        if c != "\\":
            out.append(c)
            i += 1
            continue
        n = raw[i + 1]
        i += 2
        if n == "n":
            out.append("\n")
        elif n == "t":
            out.append("\t")
        elif n == "r":
            out.append("\r")
        elif n == "u":
            if raw[i] == "{":
                j = raw.index("}", i)
                out.append(chr(int(raw[i + 1:j], 16)))
                i = j + 1
            else:
                out.append(chr(int(raw[i:i + 4], 16)))
                i += 4
        elif n == "x":
            out.append(chr(int(raw[i:i + 2], 16)))
            i += 2
        elif n == "\n":
            pass
        else:
            out.append(n)
    return "".join(out)


class Lexer:
    def __init__(self, src):
        self.s = src
        self.strings = []      # Str and Tpl, in source order
        self.tokens = []       # (start, end, text) of significant non-string tokens

    def run(self):
        self._lex(0, None)
        # neighbours: the significant token text before/after each literal
        import bisect
        starts = [t[0] for t in self.tokens]
        for lit in self.strings:
            k = bisect.bisect_left(starts, lit.start)
            lit.prev = self.tokens[k - 1][2] if k > 0 else None
            # the property name in front of ``key: <literal>`` (None when the literal is not a property value)
            lit.key = self.tokens[k - 2][2] if k > 1 and lit.prev == ":" else None
            lit.prev2 = self.tokens[k - 2][2] if k > 1 else None
            k2 = bisect.bisect_left(starts, lit.end)
            lit.next = self.tokens[k2][2] if k2 < len(self.tokens) else None
        return self

    def _regex_allowed(self, last):
        if last is None:
            return True
        if last in (")", "]", "}", "<str>", "<re>"):
            return False
        if _ID.fullmatch(last) or _NUM.fullmatch(last):
            return last in _REGEX_AFTER_KW
        return True

    def _lex(self, i, stop_at_brace):
        """Lex from ``i``; with ``stop_at_brace`` return at the ``}`` closing a template expression."""
        s, n = self.s, len(self.s)
        depth = 0
        last = None
        while i < n:
            c = s[i]
            if c in " \t\r\n\ufeff\u2028\u2029":
                i += 1
                continue
            if c == "/" and i + 1 < n and s[i + 1] == "/":
                j = s.find("\n", i)
                i = n if j < 0 else j
                continue
            if c == "/" and i + 1 < n and s[i + 1] == "*":
                j = s.find("*/", i + 2)
                i = n if j < 0 else j + 2
                continue
            if c in "\"'":
                j = i + 1
                while s[j] != c:
                    j += 2 if s[j] == "\\" else 1
                self.strings.append(Str(i, j + 1, decode(s[i + 1:j]), c))
                last = "<str>"
                i = j + 1
                continue
            if c == "`":
                tagged = last is not None and (last in (")", "]") or (_ID.fullmatch(last) and last not in _REGEX_AFTER_KW))
                i = self._template(i, tagged)
                last = "<str>"
                continue
            if c == "/" and self._regex_allowed(last):
                j, in_class = i + 1, False
                while True:
                    ch = s[j]
                    if ch == "\\":
                        j += 2
                        continue
                    if ch == "[":
                        in_class = True
                    elif ch == "]":
                        in_class = False
                    elif ch == "/" and not in_class:
                        break
                    elif ch == "\n":
                        raise ValueError(f"unterminated regex at {i}")
                    j += 1
                j += 1
                while j < n and (s[j].isalpha()):
                    j += 1
                self.tokens.append((i, j, "<re>"))
                last = "<re>"
                i = j
                continue
            m = _ID.match(s, i) or _NUM.match(s, i)
            if m and m.end() > i:
                self.tokens.append((i, m.end(), m.group()))
                last = m.group()
                i = m.end()
                continue
            m = _PUNCT.match(s, i)
            if not m:
                raise ValueError(f"unexpected character {c!r} at {i}")
            tok = m.group()
            if tok == "{":
                depth += 1
            elif tok == "}":
                if depth == 0 and stop_at_brace:
                    return i
                depth -= 1
            self.tokens.append((i, m.end(), tok))
            last = tok
            i = m.end()
        if stop_at_brace:
            raise ValueError("unterminated template expression")
        return i

    def _template(self, i, tagged):
        s = self.s
        tpl = Tpl(i)
        tpl.tagged = tagged
        self.strings.append(tpl)
        j = i + 1
        buf_start = j
        while True:
            ch = s[j]
            if ch == "\\":
                j += 2
                continue
            if ch == "`":
                tpl.quasis.append(s[buf_start:j])
                tpl.end = j + 1
                return j + 1
            if ch == "$" and s[j + 1] == "{":
                tpl.quasis.append(s[buf_start:j])
                e_start = j + 2
                e_end = self._lex(e_start, True)
                tpl.exprs.append((e_start, e_end))
                j = e_end + 1
                buf_start = j
                continue
            j += 1


def lex(src):
    return Lexer(src).run()


def quote_str(text, quote):
    """``text`` as a JS string literal in ``quote``."""
    out = text.replace("\\", "\\\\").replace(quote, "\\" + quote).replace("\n", "\\n").replace("\r", "\\r")
    out = out.replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    return quote + out + quote


def escape_quasi(text):
    """``text`` as the raw text of a template quasi."""
    return text.replace("\\", "\\\\").replace("`", "\\`").replace("${", "\\${")
