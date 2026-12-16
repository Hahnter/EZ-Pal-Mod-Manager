"""Translations.

Every piece of text the app shows goes through tr() or trn(), written in
English in the code:

    tr("Apply changes")
    tr("Selected {path}", path=p)
    trn("{n} mod", "{n} mods", count)

The English text is the key. A language file maps it to the translation:

    lang/zh.json
    {
      "language": "简体中文",
      "strings": {
        "Apply changes": "应用更改",
        "Selected {path}": "已选择 {path}",
        "{n} mod": {"other": "{n} 个模组"}
      }
    }

Anything a file doesn't translate (or translates with an empty string) stays
English, so a half-finished translation still works. A translation that
breaks a {placeholder} falls back to English for that line instead of
crashing.

Language files are read from three places, later ones winning:
  1. lang/ inside the program (translations shipped with a release)
  2. lang/ next to EZPalModManager.exe (portable use)
  3. %LOCALAPPDATA%\\PalModManager\\lang (where Load language file copies
     them, and Help translate opens)

The choice is read once, the first time any text is needed, and changing it
takes effect on the next start. That keeps every module-level label right
without having to redraw the whole app.

tools/make_template.py collects every string into lang/template.json, the
file translators copy.
"""

import json
import locale
import os
import sys
from pathlib import Path

ENGLISH = "en"
TEMPLATE_NAME = "template.json"   # every string, in English; never a language
TEMPLATE_HELP = (
    "Copy this file, rename the copy to your language code (zh.json, "
    "ko.json, pt-BR.json, ...), set \"language\" to your language's own name "
    "and replace the English text on the right of each line. Keep anything "
    "in {curly braces} exactly as it is: the app fills it in. Lines you "
    "leave in English stay English. Entries with \"one\" and \"other\" are "
    "for numbers: \"one\" is used for 1, \"other\" for everything else. "
    "Languages with more forms can add \"few\" and \"many\"; languages "
    "without plurals only need \"other\". Easier: click the globe button "
    "at the top of the app, then Help translate, and translate line by line "
    "inside the app.")

# Notes shown to translators next to strings that need them.
NOTES = {
    ", ": "Separator between items in a list: 'A, B and C'.",
    "{items} and {last}": "End of a list: 'A, B and C'.",
}

_loaded = None          # loaded state: dict, or None until first use
_problems = []        # files that could not be read, for the Language menu


# ------------------------------------------------------------------ folders
def _data_dir():
    # palpaths.data_dir() without importing palpaths, which itself uses tr()
    # while it is still being imported.
    override = os.environ.get("PMM_DATA_DIR")
    if override:
        return Path(override)
    base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~")
    return Path(base) / "PalModManager"


def user_dir():
    """Where a player puts language files. Created on demand."""
    return _data_dir() / "lang"


def _bundled():
    # PMM_BUNDLED_LANG stands in for the shipped folder (tests), so the
    # translations in lang/ don't mix with the ones a test writes.
    if os.environ.get("PMM_BUNDLED_LANG"):
        return Path(os.environ["PMM_BUNDLED_LANG"])
    if hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / "lang"
    return Path(__file__).resolve().parent / "lang"


def _folders():
    out = [_bundled()]
    if hasattr(sys, "_MEIPASS"):
        out.append(Path(sys.executable).resolve().parent / "lang")
    out.append(user_dir())
    seen, unique = set(), []
    for f in out:
        key = str(f).lower()
        if key not in seen:
            seen.add(key)
            unique.append(f)
    return unique


MAX_FILE = 4 * 1024 * 1024       # the biggest real translation is ~150 KB


def _read(path):
    try:
        if path.stat().st_size > MAX_FILE:
            raise ValueError("too big to be a language file")
        data = json.loads(path.read_text("utf-8-sig"))
    except (OSError, ValueError) as e:
        _problems.append(f"{path.name}: {e}")
        return None
    if not isinstance(data, dict) or not isinstance(data.get("strings"), dict):
        _problems.append(f"{path.name}: no \"strings\" section")
        return None
    return data


def available():
    """{code: display name} for every language that can be picked."""
    langs = {ENGLISH: "English"}
    for folder in _folders():
        try:
            files = sorted(folder.glob("*.json"))
        except OSError:
            continue
        for f in files:
            code = f.stem
            if code == ENGLISH or f.name == TEMPLATE_NAME:
                continue
            try:
                data = json.loads(f.read_text("utf-8-sig"))
                name = str(data.get("language") or code).strip() or code
            except (OSError, ValueError, AttributeError) as e:
                _problems.append(f"{f.name}: {e}")
                continue
            langs[code] = name
    return langs


def drafts():
    """Codes whose file is a machine draft no native speaker has checked yet
    ("draft": true). The language list says so, so nobody mistakes it for a
    finished translation."""
    out = {}
    for folder in _folders():
        try:
            files = sorted(folder.glob("*.json"))
        except OSError:
            continue
        for f in files:
            if f.name == TEMPLATE_NAME:
                continue
            try:
                out[f.stem] = bool(json.loads(f.read_text("utf-8-sig")).get("draft"))
            except (OSError, ValueError, AttributeError):
                continue
    return {code for code, draft in out.items() if draft}


def problems():
    """Language files that were skipped, as 'name: reason' lines."""
    _state()
    return list(dict.fromkeys(_problems))


# ----------------------------------------------------------------- settings
def _saved_choice():
    try:
        data = json.loads((_data_dir() / "settings.json").read_text("utf-8"))
        return str(data.get("language") or "")
    except (OSError, ValueError, AttributeError):
        return ""


def _system_codes():
    """The Windows display language as candidate codes: ['pt-BR', 'pt']."""
    name = ""
    try:
        import ctypes
        lcid = ctypes.windll.kernel32.GetUserDefaultUILanguage()
        name = locale.windows_locale.get(lcid, "")
    except (AttributeError, OSError, ValueError):
        pass
    if not name:
        try:
            name = locale.getlocale()[0] or ""
        except ValueError:
            name = ""
    name = name.replace("_", "-")
    if not name:
        return []
    out = [name]
    if "-" in name:
        out.append(name.split("-")[0])
    return out


def _match(code, langs):
    """The available code that best fits `code`, case-insensitively."""
    lower = {c.lower(): c for c in langs}
    if code.lower() in lower:
        return lower[code.lower()]
    base = code.split("-")[0].lower()
    if base in lower:
        return lower[base]
    for c in langs:
        if c.split("-")[0].lower() == base:
            return c
    return None


def chosen():
    """The language code in use: the saved choice, else the Windows language
    when there is a translation for it, else English."""
    return _state()["code"]


def _state():
    global _loaded
    if _loaded is not None:
        return _loaded
    _loaded = {"code": ENGLISH, "strings": {}}
    try:
        langs = available()
        # PMM_LANG picks a language for one run (tests, screenshots).
        want = os.environ.get("PMM_LANG") or _saved_choice()
        code = None
        if want == ENGLISH:
            code = ENGLISH
        elif want:
            code = _match(want, langs)
        if code is None:
            for cand in _system_codes():
                code = _match(cand, langs)
                if code:
                    break
        code = code or ENGLISH
        strings = {}
        for folder in _folders():
            if code == ENGLISH and folder == _bundled():
                continue    # English needs no file; a user's en.json can reword it
            f = folder / f"{code}.json"
            if f.is_file():
                data = _read(f)
                if data:
                    strings.update({k: v for k, v in data["strings"].items()
                                    if v not in ("", None)})
        _loaded = {"code": code, "strings": strings}
    except Exception as e:  # noqa: BLE001 -- text must never stop the app
        _problems.append(str(e))
    return _loaded


def write_template(folder):
    """Copy the shipped template into `folder`, replacing an older copy."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    src = _bundled() / TEMPLATE_NAME
    dest = folder / TEMPLATE_NAME
    data = src.read_bytes()
    if not dest.is_file() or dest.read_bytes() != data:
        dest.write_bytes(data)
    return dest


def import_file(path):
    """Copy a language file someone downloaded into the lang folder.

    Returns its language code (the file name without .json). Raises
    ValueError with a sentence to show when the file can't be used.
    """
    path = Path(path)
    code = path.stem
    if path.suffix.lower() != ".json":
        raise ValueError(tr("A language file ends in .json."))
    if path.name == TEMPLATE_NAME:
        raise ValueError(tr("That's the blank template. Copy it, rename the "
                            "copy to your language code (like zh.json) and "
                            "translate it first."))
    if not valid_code(code):
        raise ValueError(tr("Name the file after its language code, like de.json "
                            "or pt-BR.json, so the app knows which language it is."))
    try:
        if path.stat().st_size > MAX_FILE:
            raise ValueError(tr("it's far too big to be a language file"))
        data = json.loads(path.read_text("utf-8-sig"))
    except (OSError, ValueError) as e:
        raise ValueError(tr("That file couldn't be read: {error}", error=e)) from e
    if not isinstance(data, dict) or not isinstance(data.get("strings"), dict):
        raise ValueError(tr("That isn't a language file for this app: it has no "
                            "\"strings\" section."))
    dest = user_dir()
    dest.mkdir(parents=True, exist_ok=True)
    target = dest / f"{code}.json"
    if path.resolve() != target.resolve():
        target.write_bytes(path.read_bytes())
    return code


# ------------------------------------------------------- translating in-app
# Languages offered when starting a translation, each in its own name, so a
# translator never has to know a language code. Anything else: "Other".
COMMON = [
    ("zh", "简体中文", "Chinese (Simplified)"),
    ("zh-TW", "繁體中文", "Chinese (Traditional)"),
    ("ja", "日本語", "Japanese"),
    ("ko", "한국어", "Korean"),
    ("ru", "Русский", "Russian"),
    ("uk", "Українська", "Ukrainian"),
    ("pl", "Polski", "Polish"),
    ("cs", "Čeština", "Czech"),
    ("de", "Deutsch", "German"),
    ("fr", "Français", "French"),
    ("es", "Español", "Spanish"),
    ("pt-BR", "Português (Brasil)", "Portuguese (Brazil)"),
    ("it", "Italiano", "Italian"),
    ("nl", "Nederlands", "Dutch"),
    ("sv", "Svenska", "Swedish"),
    ("hu", "Magyar", "Hungarian"),
    ("tr", "Türkçe", "Turkish"),
    ("vi", "Tiếng Việt", "Vietnamese"),
    ("th", "ไทย", "Thai"),
    ("id", "Bahasa Indonesia", "Indonesian"),
]

FORM_ORDER = ("one", "few", "many", "other")


def template():
    """The shipped template: {"strings": {...}, "_notes": {...}}."""
    data = json.loads((_bundled() / TEMPLATE_NAME).read_text("utf-8-sig"))
    return {"strings": data.get("strings", {}), "notes": data.get("_notes", {})}


def forms(code):
    """The plural forms `code` uses, with example numbers for each:
    [("one", [1, 21, 31]), ("few", [2, 3, 4]), ...]."""
    seen = {}
    for n in range(0, 200):
        seen.setdefault(_form(code, n), []).append(n)
    return [(f, seen[f][:4]) for f in FORM_ORDER if f in seen]


def valid_code(code):
    import re
    return bool(re.fullmatch(r"[A-Za-z]{2,3}(-[A-Za-z0-9]{2,4})?", code or "")) \
        and code.lower() != ENGLISH


def own_file(code):
    return user_dir() / f"{code}.json"


def load_translation(code):
    """What's translated so far for `code`: the shipped file, then the
    player's own copy on top. Returns (name, translator, strings)."""
    name, who, strings = "", "", {}
    for folder in _folders():
        f = folder / f"{code}.json"
        if f.is_file():
            try:
                data = json.loads(f.read_text("utf-8-sig"))
            except (OSError, ValueError):
                continue
            if isinstance(data, dict) and isinstance(data.get("strings"), dict):
                name = str(data.get("language") or name)
                who = str(data.get("translator") or who)
                strings.update({k: v for k, v in data["strings"].items()
                                if v not in ("", None, {})})
    return name, who, strings


def save_translation(code, name, translator, strings):
    """Write the player's translation to the lang folder. Lines left empty
    are left out, so they stay English."""
    order = list(template()["strings"])
    keep = {}
    for key in order + [k for k in strings if k not in order]:
        value = strings.get(key)
        if isinstance(value, dict):
            value = {f: v for f, v in value.items() if v}
        if value:
            keep[key] = value
    data = {"language": name, "translator": translator, "strings": keep}
    target = own_file(code)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", "utf-8")
    os.replace(tmp, target)
    return target


def fields_of(text):
    """The {placeholders} in a piece of text, or None if its braces are broken."""
    import string
    try:
        return {f for _, f, _, _ in string.Formatter().parse(text) if f}
    except ValueError:
        return None


def check_line(english, text):
    """Why a translated line wouldn't work, or "" when it's fine."""
    if not text:
        return ""
    want, got = fields_of(english) or set(), fields_of(text)
    if got is None:
        return tr("A curly brace is unmatched. Copy the parts in curly braces exactly.")
    lost, extra = sorted(want - got), sorted(got - want)
    if lost:
        return tr("Keep {fields} in your text: the app fills it in.",
                  fields=" ".join("{" + f + "}" for f in lost))
    if extra:
        return tr("{fields} isn't in the English. Remove it or copy the name exactly.",
                  fields=" ".join("{" + f + "}" for f in extra))
    return ""


def reset():
    """Forget the loaded language so the next tr() reads it again (tests)."""
    global _loaded
    _loaded = None
    _problems.clear()


# ------------------------------------------------------------------ plurals
def _form(code, n):
    """CLDR plural category for whole numbers, for the common languages."""
    base = code.split("-")[0].lower()
    try:
        n = abs(int(n))
    except (TypeError, ValueError):
        return "other"
    if base in ("zh", "ja", "ko", "vi", "th", "id", "ms", "lo", "my"):
        return "other"
    if base in ("fr", "pt") and code.lower() != "pt-pt":
        return "one" if n in (0, 1) else "other"
    if base in ("ru", "uk", "be", "sr", "hr", "bs"):
        if n % 10 == 1 and n % 100 != 11:
            return "one"
        if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
            return "few"
        return "many"
    if base == "pl":
        if n == 1:
            return "one"
        if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
            return "few"
        return "many"
    if base in ("cs", "sk"):
        return "one" if n == 1 else "few" if 2 <= n <= 4 else "other"
    return "one" if n == 1 else "other"


# ---------------------------------------------------------------- lookups
def _parts(text):
    """Each {placeholder} with its conversion and format, or None if the
    braces are broken."""
    import string
    if not isinstance(text, str):
        return None
    try:
        return {(f, c, spec) for _, f, spec, c in string.Formatter().parse(text)
                if f is not None}
    except ValueError:
        return None


def _fill(text, fallback, fields):
    if not fields:
        return text
    # A translation may only use the placeholders the English uses, exactly
    # as written there. Language files come from strangers, and str.format
    # can reach attributes ({exc.__class__...}) or pad to any width.
    if text is not fallback:
        mine, theirs = _parts(text), _parts(fallback)
        if mine is None or theirs is None or not mine <= theirs:
            text = fallback
    try:
        return text.format(**fields)
    except (KeyError, IndexError, ValueError, AttributeError):
        try:
            return fallback.format(**fields)
        except (KeyError, IndexError, ValueError, AttributeError):
            return fallback


def N_(text):
    """Mark English text for the template without translating it yet.

    For text that doubles as an id (a mod's state, a filter name): the code
    keeps comparing the English, and tr() is applied where it's shown.
    """
    return text


def tr(text, /, **fields):
    """`text` in the chosen language, with {fields} filled in."""
    found = _state()["strings"].get(text)
    if isinstance(found, dict):  # a plural entry used without a number
        found = found.get("other") or found.get("one")
    return _fill(found if isinstance(found, str) else text, text, fields)


def trn(one, other, n, /, **fields):
    """The singular or plural text for the number n, in the chosen language.

    The English singular is the key. {n} is always available as a field.
    """
    state = _state()
    fields.setdefault("n", n)
    english = one if n == 1 else other
    found = state["strings"].get(one)
    if isinstance(found, dict):
        found = found.get(_form(state["code"], n)) or found.get("other")
    if not isinstance(found, str):   # a file can hold anything: 5, [1], null
        found = None
    return _fill(found or english, english, fields)
