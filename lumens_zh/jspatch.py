"""Translate the text in the page's script bundles (``client/dist/assets/*.js``) with the dictionaries."""
import json
import re

from .jslex import Str, Tpl, decode, escape_quasi, lex, quote_str

# Third-party code (three.js, PixiJS, React, loaders): no game text in there. Not ``webgl-*.js``: that one is
# the game's own duel overlay (the judge button, cut-ins).
VENDOR = re.compile(
    r"^(?:three\.module|lib|react|rolldown-runtime|GLTFLoader|cannon-es|WebGLRenderer|WebGPURenderer|"
    r"browserAll|webworkerAll|init|AbstractRenderer|BitmapFont|BufferResource|CanvasPool|CanvasRenderer|"
    r"canvasUtils|Container|curves|FederatedEventTarget|Filter|FilterSystem|GCManagedHash|Geometry|"
    r"getTexelRangeRects|getTextureBatchBindGroup|GlUniformGroupSystem|GpuUboSystem|GraphicsContext|"
    r"ParticleBuffer|RenderTargetSystem|RoomEnvironment|ViewableBuffer|es|Cache)-[\w-]{8}\.js$")
COMPARE = {"===", "!==", "==", "!="}
# ``name.startsWith(`Art`)``: a prefix matched against data the host does not send (the 3D models'
# material names), so it must stay English. Not ``includes``/``replace``: those also match translated text.
MATCH_CALLS = {"startsWith", "endsWith", "closest", "matches", "querySelector", "querySelectorAll"}
# property values that are never shown (React props, ids, kinds)
JS_SKIP_KEYS = {"className", "class", "style", "d", "href", "src", "fill", "stroke", "key", "id", "role",
                "type", "kind", "viewBox", "transform", "points", "path", "icon", "action",
                "variant", "mode", "phase", "zone", "location", "status", "state", "series",
                "rarity", "trigger", "code", "codes", "slot", "art", "image", "sound", "anim",
                "placement", "side", "align", "as", "rel", "target", "method", "name_key", "storageKey"}
_DIGIT_PH = re.compile(r"\{(\d+)\}")


def bundles(dist):
    return sorted(p for p in (dist / "assets").glob("*.js") if not VENDOR.match(p.name))


def literal_value(lit):
    """The text of a string literal or of a template without expressions; None otherwise."""
    if isinstance(lit, Str):
        return lit.value
    if not lit.tagged and not lit.exprs:
        return decode(lit.quasis[0])
    return None


def template_key(lit):
    """A template with expressions as dictionary text: ``Gain {0} LP``."""
    parts = lit.cooked()
    out = parts[0]
    for i, p in enumerate(parts[1:]):
        out += "{%d}" % i + p
    return out


def unsafe_values(sources):
    """Texts the page compares or looks up (``x === `Foo```, ``case``, object keys, ``in``): the same text
    from the host must stay as it is, so neither side translates them."""
    out = set()
    for src in sources:
        for lit in lex(src).strings:
            v = literal_value(lit)
            if v is None:
                continue
            if lit.prev in COMPARE or lit.next in COMPARE or lit.prev == "case" or lit.next == "in":
                out.add(v)
            elif isinstance(lit, Str) and lit.next == ":" and lit.prev in ("{", ","):
                out.add(v)
            elif lit.prev == "[" and lit.next == "]" and lit.prev2 not in ("(", ",", "=", ":", "return", "?"):
                out.add(v)
    return out


class Patcher:
    def __init__(self, lookup, templates, skip_keys):
        """``lookup(text) -> Chinese or None``; ``templates``: {"Gain {0} LP": "获得{0}基本分"}."""
        self.lookup = lookup
        self.templates = templates
        self.skip_keys = set(skip_keys) | JS_SKIP_KEYS
        self.count = 0

    def _skipped_key(self, key):
        return key in self.skip_keys or key.endswith(("_id", "_ids", "Id", "Ids", "_key", "_kind", "Key"))

    def walk_json(self, node, key=None):
        if isinstance(node, str):
            if key is not None and self._skipped_key(key):
                return node
            zh = self.lookup(node)
            if zh is not None:
                self.count += 1
                return zh
            return node
        if isinstance(node, dict):
            return {k: self.walk_json(v, k) for k, v in node.items()}  # a skipped key keeps only its own text
        if isinstance(node, list):
            return [self.walk_json(v, key) for v in node]
        return node

    def _patch_expr(self, expr):
        """An expression inside a translated template, with its own texts translated
        (``${armed ? `It may cheat now` : `Its next cheat arms`}``)."""
        count = self.count
        try:
            out, _ = self.patch(expr)
        except ValueError:
            out = expr
        self.count = count
        return out

    def patch(self, src):
        """``src`` with its texts translated, and how many were."""
        self.count = 0
        edits = []
        for lit in lex(src).strings:
            if lit.key is not None and self._skipped_key(lit.key):
                continue
            if lit.prev in ("import", "from") or lit.next == "from":
                continue
            if lit.prev == "(" and lit.prev2 in MATCH_CALLS:
                continue
            if isinstance(lit, Tpl) and lit.tagged:
                continue
            if isinstance(lit, Tpl) and not lit.exprs and src.endswith("JSON.parse(", 0, lit.start):
                cooked = decode(lit.quasis[0])
                try:
                    data = json.loads(cooked)
                except ValueError:
                    continue
                before = self.count
                data = self.walk_json(data)
                if self.count != before:
                    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
                    edits.append((lit.start, lit.end, "`" + escape_quasi(text) + "`"))
                continue
            value = literal_value(lit)
            if value is not None:
                zh = self.lookup(value)
                if zh is None:
                    continue
                new = quote_str(zh, lit.quote) if isinstance(lit, Str) else "`" + escape_quasi(zh) + "`"
                edits.append((lit.start, lit.end, new))
                self.count += 1
                continue
            zh = self.templates.get(template_key(lit))
            if zh is None:
                continue
            pieces = _DIGIT_PH.split(zh)  # text, index, text, index, ...
            raw = escape_quasi(pieces[0])
            for i in range(1, len(pieces), 2):
                e0, e1 = lit.exprs[int(pieces[i])]
                raw += "${" + self._patch_expr(src[e0:e1]) + "}" + escape_quasi(pieces[i + 1])
            edits.append((lit.start, lit.end, "`" + raw + "`"))
            self.count += 1
        if not edits:
            return src, 0
        out, last = [], 0
        for start, end, new in edits:
            if start < last:
                continue  # inside a literal already replaced (a template in a template)
            out.append(src[last:start])
            out.append(new)
            last = end
        out.append(src[last:])
        return "".join(out), self.count


# The page spells card types, Types and Attributes out of the host's ids itself ("spell" -> "Spell",
# "quick-play" -> "Quick-Play", attribute "dark" -> "DARK"): those spelled-out words go through
# ``globalThis.__zhcap`` (zh-caps.js, the enums table), which leaves every other word as it is.
_ZC = "((v)=>globalThis.__zhcap?globalThis.__zhcap(v):v)"
ENUM_SITES = [
    # const Cap = e => e.charAt(0).toUpperCase() + e.slice(1)
    (re.compile(r"([\w$]+)=e=>e\.charAt\(0\)\.toUpperCase\(\)\+e\.slice\(1\)"),
     lambda m: f"{m.group(1)}=e=>{_ZC}(e.charAt(0).toUpperCase()+e.slice(1))"),
    # const G = e => e.charAt(0) + e.slice(1).toLowerCase()  (attribute "LIGHT" -> "Light")
    (re.compile(r"([\w$]+)=e=>e\.charAt\(0\)\+e\.slice\(1\)\.toLowerCase\(\)"),
     lambda m: f"{m.group(1)}=e=>{_ZC}(e.charAt(0)+e.slice(1).toLowerCase())"),
    # a filter's <option>s named by the value itself (the attribute filter: `dark`, `earth`...)
    (re.compile(r"\(`option`,\{value:([\w$]+),children:\1\}"),
     lambda m: f"(`option`,{{value:{m.group(1)},children:{_ZC}({m.group(1)})}}"),
    # the English plural "s" glued after a translated word (`3 path tin` + `s`): Chinese has none
    (re.compile(r"(===1\?``:)`s`"), lambda m: m.group(1) + "``"),
    (re.compile(r"(!==1\?)`s`(:``)"), lambda m: m.group(1) + "``" + m.group(2)),
    # Capitalize without the translated Cap function, then translate the entire subtype.
    # Otherwise Quick-Play becomes 快速-播放 before the whole-name lookup can see it.
    (re.compile(r"([\w$]+)\.split\(`-`\)\.map\(([\w$]+)\)\.join\(`-`\)"),
     lambda m: f"{_ZC}({m.group(1)}.split(`-`).map(s=>s.charAt(0).toUpperCase()+s.slice(1)).join(`-`))"),
    # Type: name.replace(/(^|[\s-])(\w)/g, (e, t, n) => t + n.toUpperCase())  ("warrior" -> "Warrior")
    (re.compile(r"([\w$]+)\.replace\(/\(\^\|\[\\s-\]\)\(\\w\)/g,\(([\w$]+),([\w$]+),([\w$]+)\)=>\3\+\4\.toUpperCase\(\)\)"),
     lambda m: f"{_ZC}({m.group(0)})"),
    # card.attribute?.toUpperCase()
    (re.compile(r"([\w$]+\.attribute)(\?)?\.toUpperCase\(\)"),
     lambda m: f"{_ZC}({m.group(1)}{m.group(2) or ''}.toUpperCase())"),
    # "Upgrades: <badge> Spellproof": the upgrade's name as the host sends it (the page also looks it up)
    (re.compile(r"(className:`upgrade-name`,children:\[\(0,[\w$]+\.jsx\)\([\w$]+,\{[^{}]*\}\)),([\w$]+)\]"),
     lambda m: f"{m.group(1)},{_ZC}({m.group(2)})]"),
]


def wrap_enums(src):
    """``src`` with the spelled-out ids going through the enums table, and how many places."""
    n = 0
    for pattern, repl in ENUM_SITES:
        src, k = pattern.subn(repl, src)
        n += k
    return src, n


def caps_script(table):
    """zh-caps.js: defines ``globalThis.__zhcap`` with ``table`` ({English: Chinese})."""
    return ("// zh-patch: Chinese for the card types, Types and Attributes the page spells out itself\n"
            "globalThis.__zhcap=(function(m){return function(t){return typeof t==='string'&&"
            "Object.prototype.hasOwnProperty.call(m,t)?m[t]:t}})(" + json.dumps(table, ensure_ascii=False) + ");\n")
