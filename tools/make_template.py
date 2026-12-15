#!/usr/bin/env python3
"""Collect every translatable string into lang/template.json.

    python tools/make_template.py            rewrite lang/template.json
    python tools/make_template.py --check    fail if it is out of date
    python tools/make_template.py --lang lang/zh.json
                                             report what a translation is
                                             missing or has broken
    python tools/make_template.py --pseudo out.json
                                             write a fake translation
                                             (accented, in «brackets») for
                                             spotting text that isn't
                                             translated, or doesn't fit

Strings are found by reading the source, not by running it:
    tr("text", ...)            a line
    trn("one", "other", n)     a line with singular and plural forms
    N_("text")                 a line shown later with tr(variable)
    plural(n, "mod")           "{n} mod" / "{n} mods"

The template lists them in the order they appear, so related lines stay
together for the translator.
"""

import ast
import json
import re
import string
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import pallang  # noqa: E402

TEMPLATE = ROOT / "lang" / pallang.TEMPLATE_NAME


def literal(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def collect():
    """{english: str or {"one":..., "other":...}} in source order, plus
    a list of (file, line, problem) for calls that can't be read."""
    strings, problems = {}, []

    def add(key, value, where):
        old = strings.get(key)
        if old is not None and old != value:
            problems.append((*where, f"{key!r} is used both as a line and a plural"))
            return
        strings.setdefault(key, value)

    # The main window first: it's what a translator sees most.
    first = ["palmods_gui.py", "palwindows.py", "palinfo.py", "palui.py"]
    files = sorted(ROOT.glob("pal*.py"),
                   key=lambda p: (first.index(p.name) if p.name in first else len(first), p.name))
    for path in files:
        tree = ast.parse(path.read_text("utf8"))
        calls = sorted((n for n in ast.walk(tree) if isinstance(n, ast.Call)),
                       key=lambda n: (n.lineno, n.col_offset))
        for call in calls:
            f = call.func
            name = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ""
            where = (path.name, call.lineno)
            args = call.args
            if name in ("tr", "N_"):
                text = literal(args[0]) if args else None
                if text is None:
                    if name == "N_" or not isinstance(args[0], (ast.Name, ast.Call, ast.Subscript, ast.Attribute)):
                        problems.append((*where, f"{name}() needs plain text"))
                    continue    # tr(variable): the text is marked with N_ elsewhere
                add(text, text, where)
            elif name == "trn" and path.name != "paltext.py":
                one = literal(args[0]) if len(args) > 0 else None
                other = literal(args[1]) if len(args) > 1 else None
                if one is None or other is None:
                    problems.append((*where, "trn() needs plain text for both forms"))
                    continue
                add(one, {"one": one, "other": other}, where)
            elif name == "plural" and path.name != "paltext.py":
                one = literal(args[1]) if len(args) > 1 else None
                many = literal(args[2]) if len(args) > 2 else None
                if one is None:
                    problems.append((*where, "plural() needs a plain word"))
                    continue
                add(f"{{n}} {one}", {"one": f"{{n}} {one}",
                                     "other": f"{{n}} {many or one + 's'}"}, where)
    for key in ("{items} and {last}", ", "):     # and_list()
        strings.setdefault(key, key)
    return strings, problems


def version():
    m = re.search(r'local VERSION\s*=\s*"([^"]+)"',
                  (ROOT / "ingame" / "PalModManager" / "Scripts" / "main.lua").read_text("utf8"))
    return m.group(1) if m else ""


def build():
    strings, problems = collect()
    doc = {
        "language": "English",
        "translator": "",
        "app_version": version(),
        "_help": pallang.TEMPLATE_HELP,
        "_notes": {k: v for k, v in pallang.NOTES.items() if k in strings},
        "strings": strings,
    }
    return json.dumps(doc, ensure_ascii=False, indent=2) + "\n", problems


def fields(text):
    out = set()
    try:
        for _lit, name, _spec, _conv in string.Formatter().parse(text):
            if name is not None:
                out.add(name)
    except ValueError:
        return None
    return out


def check_lang(path):
    """Print what a language file lacks or breaks. Returns the problem count."""
    english, _ = collect()
    data = json.loads(Path(path).read_text("utf-8-sig"))
    theirs = data.get("strings", {})
    bad = 0
    missing = [k for k in english if theirs.get(k) in (None, "")]
    unused = [k for k in theirs if k not in english]
    for key, value in theirs.items():
        if key not in english:
            continue
        want = fields(key) | ({"n"} if isinstance(english[key], dict) else set())
        values = value.values() if isinstance(value, dict) else [value]
        for v in values:
            if not isinstance(v, str):
                print(f"  not text: {key!r}")
                bad += 1
                continue
            got = fields(v)
            if got is None:
                print(f"  broken braces: {key!r}\n      {v!r}")
                bad += 1
            elif got - want:
                print(f"  unknown {{{', '.join(sorted(got - want))}}} in: {key!r}")
                bad += 1
    print(f"{path}: {len(english) - len(missing)} of {len(english)} lines translated, "
          f"{len(unused)} no longer used, {bad} broken")
    return bad


ACCENTS = str.maketrans("aeiouyAEIOUYcnCN", "áéíóúýÁÉÍÓÚÝçñÇÑ")


def pseudo_text(text):
    """«Ápply chángés~~» with every {field} left exactly as it was."""
    out = []
    for lit, name, spec, conv in string.Formatter().parse(text):
        out.append(lit.translate(ACCENTS).replace("{", "{{").replace("}", "}}"))
        if name is not None:
            out.append("{" + name + (f"!{conv}" if conv else "") + (f":{spec}" if spec else "") + "}")
    body = "".join(out)
    # About a third longer, like German or French, to catch text that won't fit.
    pad = "~" * max(1, len(text) // 3)
    lead = len(body) - len(body.lstrip(" \n"))
    tail = len(body) - len(body.rstrip(" \n."))
    return body[:lead] + "«" + body[lead:len(body) - tail] + pad + "»" + body[len(body) - tail:]


def write_pseudo(path):
    strings, _ = collect()
    out = {}
    for key, value in strings.items():
        if isinstance(value, dict):
            out[key] = {form: pseudo_text(v) for form, v in value.items()}
        else:
            out[key] = pseudo_text(value)
    doc = {"language": "Pseudo (test)", "strings": out}
    Path(path).write_text(json.dumps(doc, ensure_ascii=False, indent=1), "utf8")


def main():
    if "--pseudo" in sys.argv:
        write_pseudo(sys.argv[sys.argv.index("--pseudo") + 1])
        return
    if "--lang" in sys.argv:
        files = sys.argv[sys.argv.index("--lang") + 1:]
        sys.exit(1 if sum(check_lang(f) for f in files) else 0)
    text, problems = build()
    for file, line, msg in problems:
        print(f"{file}:{line}: {msg}")
    if "--check" in sys.argv:
        # Git on Windows may check it out with CRLF line endings.
        current = (TEMPLATE.read_text("utf8") if TEMPLATE.is_file() else "").replace("\r\n", "\n")
        if current != text:
            print(f"{TEMPLATE.relative_to(ROOT)} is out of date: run tools/make_template.py")
            sys.exit(1)
        sys.exit(1 if problems else 0)
    TEMPLATE.parent.mkdir(exist_ok=True)
    TEMPLATE.write_text(text, "utf8", newline="\n")
    print(f"wrote {TEMPLATE.relative_to(ROOT)}: {text.count(chr(10))} lines")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
