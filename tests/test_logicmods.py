"""Blueprint mods in LogicMods that were called "Wrong folder".

Reported on Nexus after 1.1.3: five LogicMods paks (HatchLongPressTime_P,
NPCRandomItems_P, ...) each read "its contents say it belongs in ~mods, not
LogicMods". A pak whose own index lists no assets was taken for a content
pak, but UE5 mods often ship as an IoStore trio (.pak, .ucas, .utoc), and
then the assets, ModActor included, are listed in the .utoc.
"""
from helpers import (Checker, fake_pak, make_game, sandbox, scan, ue4ss_log,
                     use_game)

SB = sandbox("logicmods")
import palmods                            # noqa: E402

check = Checker()
game = use_game(make_game(SB))
win64 = game / "Pal/Binaries/Win64"
logic = game / "Pal/Content/Paks/LogicMods"
tilde = game / "Pal/Content/Paks/~mods"


def iostore(folder, stem, utoc_names, pak_files=("AssetRegistry.bin",)):
    """An IoStore mod: a .pak listing no assets, plus a .ucas and a .utoc
    whose directory index names the real files."""
    fake_pak(folder / f"{stem}.pak", "../../../", list(pak_files))
    (folder / f"{stem}.ucas").write_bytes(b"\0" * 64)
    idx = b"".join(len(n).to_bytes(4, "little") + n.encode() + b"\0"
                   for n in utoc_names)
    (folder / f"{stem}.utoc").write_bytes(b"-==--==--==--==-" + b"\0" * 32 + idx)


def row(data, name):
    return next(p for p in data["pak_mods"] if p["name"] == name)


check.section("IoStore blueprint mods in LogicMods")
iostore(logic, "HatchLongPressTime_P",
        ["Pal", "Content", "Mods", "HatchLongPressTime", "ModActor.uasset"])
iostore(logic, "RegenAmmo_P", ["Mods", "RegenAmmo", "ModActor.uasset",
                               "BP_Regen.uasset"])
paths, data = scan(game)
for name in ("HatchLongPressTime_P", "RegenAmmo_P"):
    p = row(data, name)
    check(f"{name} belongs in LogicMods", p["expected_folder"] == "LogicMods", p)
    check(f"{name} isn't misplaced", not p["misplaced"], p)

check.section("an IoStore content mod is still told apart")
iostore(logic, "NiceSky_P", ["Pal", "Content", "Sky", "T_Sky.uasset"])
p = row(scan(game)[1], "NiceSky_P")
check("a content pak in LogicMods is still flagged", p["misplaced"]
      and p["expected_folder"] == "~mods", p)
for ext in ("pak", "ucas", "utoc"):
    (logic / f"NiceSky_P.{ext}").unlink()

check.section("when nothing says, nothing is claimed")
# A .pak that lists no assets and has no readable .utoc beside it: its
# assets are somewhere we can't see, so it is not called misplaced.
iostore(logic, "MHGameSetting_P", [])
(logic / "MHGameSetting_P.utoc").write_bytes(b"\x8f\x12" * 64)   # encrypted
fake_pak(logic / "NPCRandomItems_P.pak", "../../../", ["AssetRegistry.bin"])
paths, data = scan(game)
for name in ("MHGameSetting_P", "NPCRandomItems_P"):
    p = row(data, name)
    check(f"{name} is undetermined, not misplaced",
          p["expected_folder"] is None and not p["misplaced"], p)

check.section("what BPModLoaderMod started is in the right place")
# A plain .pak whose index we read as content, but the UE4SS log shows
# BPModLoaderMod starting it: that's the final word.
fake_pak(logic / "NPCRandomSkillFruit_P.pak", "../../../Pal/Content/",
         ["Pal/Data/DT_Fruit.uasset"])
p = row(scan(game)[1], "NPCRandomSkillFruit_P")
check("without the log it reads as a content pak", p["misplaced"], p)
ue4ss_log(win64 / "ue4ss/UE4SS.log", [],
          extra=["[BPModLoaderMod] Name == NPCRandomSkillFruit_P"])
p = row(scan(game)[1], "NPCRandomSkillFruit_P")
check("started by BPModLoaderMod, so it's where it belongs",
      not p["misplaced"] and p["expected_folder"] == "LogicMods", p)
check("and reads as loaded", p["loaded"], p)

check.section("what was right before stays right")
fake_pak(logic / "Classic_P.pak", "../../../",
         ["Pal/Content/Mods/Classic/ModActor.uasset"])
fake_pak(tilde / "Outfit_P.pak", "../../../", ["Pal/Content/Outfit/T_O.uasset"])
fake_pak(tilde / "WrongBP_P.pak", "../../../",
         ["Pal/Content/Mods/WrongBP/ModActor.uasset"])
data = scan(game)[1]
check("a classic blueprint pak in LogicMods is fine",
      not row(data, "Classic_P")["misplaced"])
check("a content pak in ~mods is fine", not row(data, "Outfit_P")["misplaced"])
check("a blueprint pak in ~mods is still flagged",
      row(data, "WrongBP_P")["misplaced"]
      and row(data, "WrongBP_P")["expected_folder"] == "LogicMods")

check.section("installing an IoStore blueprint mod")
import palinstall                          # noqa: E402
import zipfile                             # noqa: E402
src = SB / "src"
src.mkdir()
iostore(src, "BlueMod_P", ["Mods", "BlueMod", "ModActor.uasset"])
arc = SB / "BlueMod.zip"
with zipfile.ZipFile(arc, "w") as z:
    for f in sorted(src.iterdir()):
        z.write(f, f.name)
plan = palinstall.inspect(arc)
palinstall.apply(plan)
palinstall.discard(plan)
check("it goes to LogicMods, all three files",
      all((logic / f"BlueMod_P.{e}").is_file() for e in ("pak", "ucas", "utoc")))
check("with no warning", plan["warnings"] == [], plan["warnings"])

# Second report: three IoStore mods each read "X overrides 1 of its files
# (likely)" and "Didn't start", with no reason given. Every IoStore .pak
# carries its own AssetRegistry.bin; that is not a game file they share.
check.section("IoStore mods don't clash over their AssetRegistry.bin")
import palsafety                           # noqa: E402
for f in list(logic.iterdir()):
    f.unlink()
for stem in ("HatchLongPressTime_P", "MHGameSetting_P", "RegenAmmo_P"):
    iostore(logic, stem, ["Mods", stem[:-2], "ModActor.uasset"],
            pak_files=("Pal/AssetRegistry.bin",))
paths, data = scan(game)
check("no conflicts between them", data["conflicts"]["pairs"] == [],
      data["conflicts"]["pairs"])
fake_pak(tilde / "SkyA_P.pak", "../../../", ["Pal/AssetRegistry.bin",
                                            "Pal/Content/Sky/T_Sky.uasset"])
fake_pak(tilde / "SkyB_P.pak", "../../../", ["Pal/AssetRegistry.bin",
                                            "Pal/Content/Sky/T_Sky.uasset",
                                            "Pal/Content/Sky/T_Sky.uexp"])
pairs = scan(game)[1]["conflicts"]["pairs"]
check("a real shared asset still clashes, counted once",
      len(pairs) == 1 and pairs[0]["assets"] == 1, pairs)
for f in ("SkyA_P.pak", "SkyB_P.pak"):
    (tilde / f).unlink()

check.section("BPModLoaderMod's log is read in full")
ue4ss_log(win64 / "ue4ss/UE4SS.log", [], extra=[
    "[BPModLoaderMod] Loading mod [Priority: #1]: HatchLongPressTime_P",
    "[BPModLoaderMod] Loading mod: MHGameSetting_P",
    "[BPModLoaderMod] ModClass for 'MHGameSetting_P' is not valid",
])
data = scan(game)[1]
p = row(data, "HatchLongPressTime_P")
check("'Loading mod' with a priority counts as loaded", p["loaded"], p)
p = row(data, "MHGameSetting_P")
check("a mod whose blueprint wasn't found isn't loaded",
      not p["loaded"] and "older version of Palworld" in (p["bp_failure"] or ""), p)
check("one it never mentioned isn't loaded", not row(data, "RegenAmmo_P")["loaded"])

check.section("the notes say what's wrong, in plain words")
from helpers import hidden_tk, silence_dialogs   # noqa: E402
root, pump, errors = hidden_tk()
import palmods_gui as G                    # noqa: E402
silence_dialogs(G)
app = G.App(root)
pump(0.6)
rows = {e["name"]: e for e in app._entries_cache}
check("loaded one is working", rows["HatchLongPressTime_P"]["state"] == "working",
      rows["HatchLongPressTime_P"])
failed = rows["MHGameSetting_P"]
check("a failed one is an error, with the reason",
      failed["state"] == "error"
      and failed["note"].startswith("The game couldn't find the blueprint"), failed)
silent = rows["RegenAmmo_P"]
check("one BPModLoaderMod skipped says so",
      silent["state"] == "didn't start"
      and "didn't pick this mod up" in silent["note"], silent)
check("no clash notes from AssetRegistry.bin",
      not any("same game file" in e["note"] for e in rows.values()))

ue4ss_log(win64 / "ue4ss/UE4SS.log", ["SomeLuaMod"])
app.reload(full=True)
pump(0.3)
note = next(e["note"] for e in app._entries_cache if e["name"] == "RegenAmmo_P")
check("if BPModLoaderMod didn't run at all, that's the reason",
      "BPModLoaderMod" in note and "didn't run" in note, note)

fake_pak(tilde / "Clash_P.pak", "../../../", ["Pal/Content/Sky/T_Sky.uasset"])
fake_pak(tilde / "zClash_P.pak", "../../../", ["Pal/Content/Sky/T_Sky.uasset"])
app.reload(full=True)
pump(0.3)
rows = {e["name"]: e for e in app._entries_cache}
lines = rows["Clash_P"]["note"].split("\n")
check("each note is its own sentence on its own line",
      all(ln[:1].isupper() and ln.endswith(".") for ln in lines) and lines, lines)
check("a clash names the other mod and what it means",
      "zClash_P" in rows["Clash_P"]["note"]
      and "may not fully work" in rows["Clash_P"]["note"], rows["Clash_P"]["note"])
root.destroy()

check.finish(errors)
