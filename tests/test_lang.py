"""Translations: language files, fallbacks, plurals, and a whole window in a
pseudo-language to catch text that never reaches tr()."""
import json
import os
import re
import subprocess
import sys

from helpers import (ROOT, Checker, fake_pak, hidden_tk, lua_mod, make_game, sandbox,
                     silence_dialogs, use_game, write_log)

SB = sandbox("lang")
# Only the template from lang/: the shipped translations get their own
# check below, and must not mix with the files these tests write.
_shipped = SB / "shipped-lang"
_shipped.mkdir()
(_shipped / "template.json").write_bytes((ROOT / "lang" / "template.json").read_bytes())
os.environ["PMM_BUNDLED_LANG"] = str(_shipped)
import pallang                              # noqa: E402

check = Checker()
user = pallang.user_dir()
user.mkdir(parents=True, exist_ok=True)


def lang_file(code, strings, name=None, folder=user):
    (folder / f"{code}.json").write_text(
        json.dumps({"language": name or code, "strings": strings}, ensure_ascii=False),
        "utf-8")


def use(code):
    os.environ["PMM_LANG"] = code
    pallang.reset()


check.section("shipped translations")
shipped = sorted(p for p in (ROOT / "lang").glob("*.json") if p.name != "template.json")
check("lang/ has translations", len(shipped) >= 1, [p.name for p in shipped])
for path in shipped:
    data = json.loads(path.read_text("utf-8"))
    strings = data["strings"]
    english = json.loads((ROOT / "lang" / "template.json").read_text("utf-8"))["strings"]
    broken = []
    for key, value in strings.items():
        eng = english.get(key)
        if eng is None:
            broken.append(("unused", key))
            continue
        for form, text in (value.items() if isinstance(value, dict) else [("", value)]):
            base = eng if isinstance(eng, str) else eng.get("one" if form == "one" else "other")
            why = pallang.check_line(base, text)
            if why:
                broken.append((form, key, why))
    check(f"{path.name}: names its language", bool(data.get("language")))
    check(f"{path.name}: every line keeps its {{placeholders}}", not broken, broken[:5])
    check(f"{path.name}: covers the whole template", set(strings) >= set(english),
          sorted(set(english) - set(strings))[:5])

check.section("untrusted language files")
lang_file("xa", {"Install failed:\n\n{exc}": "Boom {exc.__class__.__init__.__globals__}",
                 "Hi {name}": "Hola {name:>99999999}",
                 "Bye {name}": "Adiós {name}"}, folder=user)
use("xa")
from pallang import tr  # noqa: E402
check("attribute access in a translation falls back to English",
      tr("Install failed:\n\n{exc}", exc=ValueError("x")) == "Install failed:\n\nx")
check("a format the English doesn't use falls back", tr("Hi {name}", name="A") == "Hi A")
check("a plain translated placeholder still works", tr("Bye {name}", name="A") == "Adiós A")
lang_file("xa", {"{n} mod": {"one": 5, "other": [1]}, "Install": 123}, folder=user)
use("xa")
from pallang import trn  # noqa: E402
check("a plural form that isn't text falls back, no crash",
      trn("{n} mod", "{n} mods", 2) == "2 mods")
check("a line that isn't text falls back, no crash", tr("Install") == "Install")
(user / "xa.json").unlink()
use("en")
bad = SB / "not a code.json"
bad.write_text('{"strings": {}}', "utf-8")
try:
    pallang.import_file(bad)
    check("a file not named after a language code is refused", False)
except ValueError:
    check("a file not named after a language code is refused", True)
big = SB / "big" / "xb.json"
big.parent.mkdir()
big.write_bytes(b'{"strings": {}, "pad": "' + b"x" * (pallang.MAX_FILE + 1) + b'"}')
try:
    pallang.import_file(big)
    check("a file too big to be a translation is refused", False)
except ValueError:
    check("a file too big to be a translation is refused", True)

check.section("template")
res = subprocess.run([sys.executable, str(ROOT / "tools" / "make_template.py"), "--check"],
                     capture_output=True, text=True, encoding="utf-8", cwd=str(ROOT))
check("lang/template.json matches the source", res.returncode == 0, res.stdout + res.stderr)
template = json.loads((ROOT / "lang" / pallang.TEMPLATE_NAME).read_text("utf8"))
check("template has hundreds of lines", len(template["strings"]) > 500, len(template["strings"]))
check("template values are the English", all(
    (v == k) if isinstance(v, str) else v.get("one") == k
    for k, v in template["strings"].items()))

check.section("English")
use("en")
check("tr() without a file is the English", pallang.tr("Apply changes") == "Apply changes")
check("fields are filled", pallang.tr("Selected {name}", name="X") == "Selected X")
check("trn singular", pallang.trn("{n} mod", "{n} mods", 1) == "1 mod")
check("trn plural", pallang.trn("{n} mod", "{n} mods", 3) == "3 mods")
check("text with braces and no fields is left alone",
      pallang.tr("Keep {curly braces}") == "Keep {curly braces}")
check("English is listed", pallang.available().get("en") == "English")
check("the template is not a language", "template" not in pallang.available())

check.section("a translation")
lang_file("de", {
    "Apply changes": "Änderungen anwenden",
    "Selected {name}": "{name} ausgewählt",
    "{n} mod": {"one": "{n} Mod", "other": "{n} Mods"},
    "Broken {name}": "Kaputt {nmae}",
    "Empty": "",
}, "Deutsch")
check("listed under its own name", pallang.available().get("de") == "Deutsch")
use("de")
check("chosen", pallang.chosen() == "de")
check("translated", pallang.tr("Apply changes") == "Änderungen anwenden")
check("fields move with the words", pallang.tr("Selected {name}", name="X") == "X ausgewählt")
check("plural one", pallang.trn("{n} mod", "{n} mods", 1) == "1 Mod")
check("plural other", pallang.trn("{n} mod", "{n} mods", 0) == "0 Mods")
check("untranslated stays English", pallang.tr("Undo") == "Undo")
check("empty stays English", pallang.tr("Empty") == "Empty")
check("a broken placeholder falls back to English",
      pallang.tr("Broken {name}", name="X") == "Broken X")
check("an unknown code falls back to English", (use("xx"), pallang.chosen())[1] == "en")
use("de-AT")
check("a regional code finds the language", pallang.chosen() == "de")

check.section("plural rules")
lang_file("ru", {"{n} mod": {"one": "{n} мод", "few": "{n} мода", "many": "{n} модов"}})
use("ru")
check("ru 1 / 21 one", pallang.trn("{n} mod", "{n} mods", 21) == "21 мод")
check("ru 3 few", pallang.trn("{n} mod", "{n} mods", 3) == "3 мода")
check("ru 11 many", pallang.trn("{n} mod", "{n} mods", 11) == "11 модов")
lang_file("zh", {"{n} mod": "{n} 个模组", "Apply changes": "应用更改"}, "简体中文")
use("zh")
check("a plain string covers every number", pallang.trn("{n} mod", "{n} mods", 5) == "5 个模组")
check("plural() helper goes through it", __import__("paltext").plural(2, "mod") == "2 个模组")
check("and_list() separators translate",
      (lang_file("zh", {", ": "、", "{items} and {last}": "{items}和{last}"}), use("zh"),
       __import__("paltext").and_list(["A", "B", "C"]))[2] == "A、B和C")

check.section("bad files")
(user / "bad.json").write_text("{ not json", "utf-8")
use("bad")
check("an unreadable file doesn't stop anything", pallang.tr("Apply changes") == "Apply changes")
check("and is reported", any("bad.json" in p for p in pallang.problems()), pallang.problems())
(user / "bad.json").unlink()

check.section("saved choice")
os.environ.pop("PMM_LANG")
(SB / "data").mkdir(exist_ok=True)
(SB / "data" / "settings.json").write_text(json.dumps({"language": "de"}), "utf-8")
pallang.reset()
check("settings.json picks the language", pallang.chosen() == "de")
(SB / "data" / "settings.json").write_text(json.dumps({"language": "en"}), "utf-8")
pallang.reset()
check("English can be chosen over the Windows language", pallang.chosen() == "en")

check.section("template copy")
dest = pallang.write_template(SB / "tmpl")
check("write_template copies the shipped file",
      dest.read_bytes() == (ROOT / "lang" / pallang.TEMPLATE_NAME).read_bytes())

# --------------------------------------------------------------- whole window
check.section("main window in a pseudo-language")
pseudo = SB / "pseudo.json"
subprocess.run([sys.executable, str(ROOT / "tools" / "make_template.py"), "--pseudo", str(pseudo)],
               check=True, cwd=str(ROOT))
(user / "xx.json").write_bytes(pseudo.read_bytes())
use("xx")
check("pseudo chosen", pallang.chosen() == "xx")

game = use_game(make_game(SB))
win64 = game / "Pal/Binaries/Win64"
mods = win64 / "ue4ss/Mods"
paks = game / "Pal/Content/Paks"
lua_mod(mods, "PalMiniMap", extra={"config.ini": "[keys]\nmenu = F5\n"})
lua_mod(mods, "OffMod", enabled=False)
lua_mod(mods, "BrokenMod")
fake_pak(paks / "~mods/NiceSky_P.pak", "../../../", ["Pal/Content/Sky/T_Sky.uasset"])
fake_pak(paks / "LogicMods/Wrong.pak", "../../../", ["Pal/Content/Sky/T_Sky2.uasset"])
write_log(win64, ["PalMiniMap"])

import tkinter as tk                        # noqa: E402
root, pump, errors = hidden_tk()
import palmods_gui as G                     # noqa: E402
silence_dialogs(G)
app = G.App(root)
pump(0.6)


def texts(widget):
    out, stack = [], [widget]
    while stack:
        w = stack.pop()
        stack.extend(w.winfo_children())
        try:
            t = w.cget("text")
        except tk.TclError:
            continue
        if t:
            out.append(str(t))
    return out


# Text that comes from mods, files and numbers, not from the app.
DATA = re.compile(r"PalMiniMap|OffMod|BrokenMod|NiceSky_P|Wrong|UE4SS|F5|"
                  r"EZ Pal Mod Manager|Palworld|\d+|[\w.-]+\.(pak|txt|dll|ini|json|lua)|"
                  r"pmm-|Steam|Win64|ue4ss|~mods|LogicMods|Pal\b|lua|pak|c\+\+|"
                  r"Nexus|CurseForge|^menu$|\[keys\]|Pseudo \(test\)|English|Deutsch")


def untranslated(items):
    bad = []
    for t in items:
        if "«" in t or re.fullmatch(r"PY_VAR\d+", t) or re.match(r"[A-Z]:\\", t):
            continue
        rest = DATA.sub("", t)
        if re.search(r"[A-Za-z]{3,}", rest):
            bad.append(t)
    return bad


shown = texts(root)
check("no errors drawing the window", not errors, errors)
check("the window shows pseudo text", sum("«" in t for t in shown) > 10, len(shown))
missing = untranslated(shown)
check("every label in the main window is translated", not missing, missing)

check("menu title keeps the English word", "(Language)" in app._language_label(),
      app._language_label())

check.section("language window")
lw = G.LanguageWindow(app)
pump(0.2)
names_shown = texts(lw)
check("lists English and the translations",
      "English" in names_shown and "Pseudo (test)" in names_shown, names_shown)
check("the globe button names the language in use",
      any(t.strip() == "Pseudo (test)" for t in texts(app.root.winfo_children()[0])))
picked = []
app.set_language = lambda code, reload=False: picked.append((code, reload))
lw._pick("de")
check("clicking a language switches to it", picked == [("de", False)], picked)

# Load language file: a file someone sent, from anywhere on disk.
sent = SB / "downloads" / "ko.json"
sent.parent.mkdir(exist_ok=True)
sent.write_text(json.dumps({"language": "한국어", "strings": {"Install": "설치"}},
                           ensure_ascii=False), "utf-8")
lw = G.LanguageWindow(app)
G.filedialog.askopenfilename = lambda **kw: str(sent)
picked.clear()
lw._load()
check("load copies it into the lang folder", (user / "ko.json").is_file())
check("and switches to it", picked == [("ko", False)], picked)
check("and lists it", pallang.available().get("ko") == "한국어")
for bad, why in ((SB / "downloads" / "template.json", "the template"),
                 (SB / "downloads" / "notes.txt", "not .json"),
                 (SB / "downloads" / "broken.json", "not JSON")):
    bad.write_text("{ nope" if why == "not JSON" else json.dumps({"strings": {}}), "utf-8")
    try:
        pallang.import_file(bad)
        check(f"refuses {why}", False)
    except ValueError as exc:
        check(f"refuses {why}, saying why", str(exc) != "", str(exc))
sent2 = SB / "downloads" / "xx.json"
sent2.write_bytes(pseudo.read_bytes())
lw = G.LanguageWindow(app)
G.filedialog.askopenfilename = lambda **kw: str(sent2)
picked.clear()
lw._load()
check("loading the language in use again restarts to read it", picked == [("xx", True)], picked)

check.section("first launch")
restarted = []
app.restart = lambda: restarted.append(True)
settings = SB / "data" / "settings.json"
saved_lang = os.environ.pop("PMM_LANG")
settings.write_text(json.dumps({"language": ""}), "utf-8")
check("asks when there's a translation and no choice yet", app._should_ask_language())
settings.write_text(json.dumps({"language": "en"}), "utf-8")
check("doesn't ask once a language is chosen", not app._should_ask_language())
os.environ["PMM_LANG"] = saved_lang
settings.write_text(json.dumps({"language": ""}), "utf-8")
first = G.LanguageWindow(app, first_run=True)
first._pick("de")
check("first launch: picking another language restarts", restarted == [True])
check("and saves the choice", json.loads(settings.read_text("utf-8")).get("language") == "de")
settings.write_text(json.dumps({"language": ""}), "utf-8")
after = []
first = G.LanguageWindow(app, first_run=True, then=lambda: after.append(True))
first._close()
check("closing keeps the current language and doesn't ask again",
      json.loads(settings.read_text("utf-8")).get("language") == "xx")
check("then carries on (to finding Palworld)", after == [True])

check.section("translate window")
import paltranslate                         # noqa: E402
tw = paltranslate.TranslateWindow(app)
pump(0.2)
check("starts with a list of languages by name",
      any("日本語" in tw.choice_list.get(i) for i in range(tw.choice_list.size())))
idx = next(i for i, c in enumerate(tw.choices) if c[0] == "ja")
tw.choice_list.selection_set(idx)
tw._start()
pump(0.1)
check("opens the editor on the first line", tw.current == tw.keys[0], tw.current)
tw.boxes[""].insert("1.0", "すべて")
tw._step(1)
ja = user / "ja.json"
check("Enter saves the line to ja.json", ja.is_file() and
      json.loads(ja.read_text("utf-8"))["strings"].get(tw.keys[0]) == "すべて")
check("and moves to the next line", tw.current == tw.keys[1], tw.current)
key = next(k for k in tw.keys if k == "{n} mod")
tw._show(key)
check("number lines ask once for Japanese (no plurals)", list(tw.boxes) == ["other"], list(tw.boxes))
tw.boxes["other"].insert("1.0", "モッド")
tw._step(1)
check("a line that drops {n} isn't saved", key not in json.loads(ja.read_text("utf-8"))["strings"])
check("and says why", "{n}" in tw.problem.cget("text"), tw.problem.cget("text"))
tw.boxes["other"].delete("1.0", "end")
tw.boxes["other"].insert("1.0", "{n} 個のモッド")
tw._step(1)
check("fixed, it's saved", json.loads(ja.read_text("utf-8"))["strings"].get(key) == {"other": "{n} 個のモッド"})
tw.destroy()
ru = paltranslate.TranslateWindow(app, "ru")
ru._show("{n} mod")
check("Russian asks for its three number forms", list(ru.boxes) == ["one", "few", "many"], list(ru.boxes))
ru.destroy()
check("a finished translation is listed as a language", pallang.available().get("ja"))
picked.clear()
tw = paltranslate.TranslateWindow(app, "ja")
tw._use_now()
check("Use it now switches to it", picked == [("ja", True)], picked)

import palwindows as W                      # noqa: E402
cfg_entry = next(e for e in app._entries_cache if e["name"] == "PalMiniMap")
windows = {
    "conflicts": app.open_conflicts,
    "log": app.open_log,
    "backups": app.open_backups,
    "load order": app.open_load_order,
    "cleanup": lambda: W.CleanupWindow(app),
    "session": lambda: W.SessionWindow(app, 12),
    "mod info": lambda: app.open_info(cfg_entry),
    "setup": lambda: G.SetupWindow(app),
    "configure": lambda: G.ConfigWindow(app, cfg_entry["name"], cfg_entry["configs"]),
    "language": lambda: G.LanguageWindow(app),
    "translate": lambda: paltranslate.TranslateWindow(app, "xx"),
}
for name, opener in windows.items():
    before = set(root.winfo_children())
    try:
        opener()
    except Exception as exc:  # noqa: BLE001
        errors.append(f"{name}: {exc!r}")
        continue
    pump(0.3)
    new = [w for w in root.winfo_children() if w not in before]
    # The translate window shows the English line being translated: that's
    # the point of it, not an untranslated label.
    english = {str(getattr(w, "english", {}).get(getattr(w, "current", None), ""))
               for w in new}
    found = untranslated([t for w in new for t in texts(w) if t not in english] +
                         [w.title() for w in new if isinstance(w, tk.Toplevel)])
    check(f"{name}: translated", not found, found)
    for w in new:
        w.destroy()

check("no errors in other windows", not errors, errors)
root.destroy()
check.finish(errors)
