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

check.finish()
