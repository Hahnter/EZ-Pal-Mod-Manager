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
                  r"Nexus|CurseForge|^menu$|\[keys\]")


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

menu = app._language_menu(root)
labels = [menu.entrycget(i, "label") for i in range(menu.index("end") + 1)
          if menu.type(i) == "command"]
check("language menu lists English and the translations",
      any("English" in lab for lab in labels) and any("Pseudo" in lab for lab in labels), labels)
check("the current language is ticked", any(lab.startswith("✓") and "Pseudo" in lab
                                            for lab in labels), labels)
check("menu title keeps the English word", "(Language)" in app._language_label(),
      app._language_label())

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
    found = untranslated([t for w in new for t in texts(w)] +
                         [w.title() for w in new if isinstance(w, tk.Toplevel)])
    check(f"{name}: translated", not found, found)
    for w in new:
        w.destroy()

check("no errors in other windows", not errors, errors)
root.destroy()
check.finish(errors)
