"""Game Pass / Microsoft Store installs: a GDK build, so the game and UE4SS
live in Pal\\Binaries\\WinGDK and there is no Win64 folder at all.

Reported on Nexus: the app said "not a valid installation" for every folder
of C:\\XboxGames\\Palworld, because it only looked for Win64.
"""
import io
import json
import zipfile
from pathlib import Path

from helpers import Checker, make_game, sandbox, scan, use_game

SB = sandbox("gamepass")
import palget, palinstall, palmods, palpaths, palsafety   # noqa: E402

check = Checker()

# The layout from the report: <drive>\XboxGames\Palworld\Content is the game
# root, and Palworld-WinGDK-Shipping.exe sits in Content\Pal\Binaries\WinGDK.
xbox = SB / "XboxGames" / "Palworld"
game = make_game(xbox, ue4ss=None, binaries="WinGDK")
game = game.rename(xbox / "Content")
gdk = game / "Pal/Binaries/WinGDK"

check.section("the install is recognised")
check("no Win64 folder, like the real thing",
      not (game / "Pal/Binaries/Win64").exists())
ok, msg = palpaths.validate(game)
check("a WinGDK install is valid", ok, msg)
check("it is the game, not a server", palpaths.kind_of(game) == "client")
check("its binaries folder is WinGDK", palpaths.binaries(game) == gdk,
      palpaths.binaries(game))

# Every folder the reporter tried, from the drive down to Binaries.
for picked in (SB / "XboxGames", xbox, game, game / "Pal",
               game / "Pal/Binaries", gdk, gdk / "Palworld-WinGDK-Shipping.exe"):
    check(f"picking {picked.relative_to(SB)} finds it",
          palpaths.normalise(picked) == game, palpaths.normalise(picked))

ok, msg = palpaths.validate(SB)
check("a folder with no game still says why, naming both",
      not ok and "WinGDK" in msg and "Win64" in msg, msg)

check.section("a Steam install is unchanged")
steam = make_game(SB / "steam", ue4ss=None)
check("Win64 is still valid", palpaths.validate(steam)[0])
check("and its binaries folder is Win64",
      palpaths.binaries(steam) == steam / "Pal/Binaries/Win64")

check.section("mods go next to the game")
use_game(game)
paths, data = scan(game)
check("discover uses WinGDK", paths["win64"] == gdk, paths["win64"])
check("UE4SS mods go in WinGDK\\ue4ss\\Mods",
      paths["ue4ss_mods"] == gdk / "ue4ss/Mods", paths["ue4ss_mods"])
st = data["ue4ss"]
check("UE4SS is reported missing, not the install", st["state"] == "missing",
      st["state"])

check.section("Install UE4SS puts it in WinGDK")
buf = io.BytesIO()
with zipfile.ZipFile(buf, "w") as z:
    z.writestr("ue4ss/UE4SS.dll", "dll")
    z.writestr("ue4ss/MemberVariableLayout.ini", "[layout]")
    z.writestr("ue4ss/Mods/mods.txt", "BPModLoaderMod : 1\r\n")
    z.writestr("ue4ss/Mods/BPModLoaderMod/Scripts/main.lua", "print('bp')")
    z.writestr("dwmapi.dll", "proxy")
zip_path = SB / "ue4ss.zip"
zip_path.write_bytes(buf.getvalue())
results, parked = palget.install_ue4ss(zip_path, paths)
check("UE4SS.dll landed in WinGDK\\ue4ss", (gdk / "ue4ss/UE4SS.dll").is_file())
check("dwmapi.dll is next to the WinGDK exe", (gdk / "dwmapi.dll").is_file())
check("nothing made a Win64 folder", not (game / "Pal/Binaries/Win64").exists())
paths, data = scan(game)
check("and it now reads as installed", data["ue4ss"]["state"] != "missing",
      data["ue4ss"])

check.section("a mod archive laid out for Steam installs into WinGDK")
src = SB / "src"
mod = src / "Pal/Binaries/Win64/ue4ss/Mods/CoolMod"
(mod / "Scripts").mkdir(parents=True)
(mod / "Scripts/main.lua").write_text("print('hi')")
arc = SB / "CoolMod.zip"
with zipfile.ZipFile(arc, "w") as z:
    for p in sorted(src.rglob("*")):
        if p.is_file():
            z.write(p, p.relative_to(src).as_posix())
plan = palinstall.inspect(arc)
palinstall.apply(plan)
palinstall.discard(plan)
check("the mod is in WinGDK\\ue4ss\\Mods",
      (gdk / "ue4ss/Mods/CoolMod/Scripts/main.lua").is_file())
check("still no Win64 folder", not (game / "Pal/Binaries/Win64").exists())
paths, data = scan(game)
names = [e["name"] for e in data["ue4ss_mods"]]
check("and it is listed", "CoolMod" in names, names)

check.section("knowing when the game runs")
check("the Game Pass process counts as Palworld running",
      "palworld-wingdk-shipping.exe" in palsafety.CLIENT_PROCESSES)
info = palsafety.build_info(game)
check("the build is read from the WinGDK exe", info["source"] == "files", info)

check.finish()
