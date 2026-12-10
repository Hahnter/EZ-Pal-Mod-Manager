"""Game Pass / Microsoft Store installs: a GDK build, so the game and UE4SS
live in Pal\\Binaries\\WinGDK and there is no Win64 folder at all.

Reported on Nexus: the app said "not a valid installation" for every folder
of C:\\XboxGames\\Palworld, because it only looked for Win64.
"""
import io
import json
import zipfile
from pathlib import Path

from helpers import (Checker, fake_pak, hidden_tk, make_game, sandbox, scan,
                     silence_dialogs, use_game)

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

# Reported on Nexus after 1.1.2: Pal-WinGDK.pak, the game's own archive, was
# listed as a mod "in the wrong folder", and the player moved it out of
# Pal\Content\Paks into the game's Mods folder. Palworld can't start then.
check.section("the game's own archive is never a mod")
paks = game / "Pal/Content/Paks"
for ext in ("pak", "ucas", "utoc"):
    (paks / f"Pal-WinGDK.{ext}").write_bytes(b"base game " + ext.encode())
fake_pak(paks / "~mods/NiceSky_P.pak", "../../../", ["Pal/Content/Sky/T_Sky.uasset"])
paths, data = scan(game)
names = [p["name"] for p in data["pak_mods"]]
check("Pal-WinGDK isn't listed", "Pal-WinGDK" not in names, names)
check("a real pak mod still is", "NiceSky_P" in names, names)
check("in place, nothing is reported", data["base_archive"] == [],
      data["base_archive"])
check("Pal-Windows and Pal-WinGDK are both the base archive",
      palmods.is_base_archive("Pal-Windows.pak")
      and palmods.is_base_archive("pal-wingdk.utoc")
      and palmods.is_base_archive("Pal-WinGDK.pak.disabled")
      and not palmods.is_base_archive("Pal-WinGDK-Extras_P.pak")
      and not palmods.is_base_archive("MyPal-WinGDK.pak"))

check.section("moved into the game's Mods folder, as the player did")
(game / "Mods").mkdir(exist_ok=True)
(paks / "Pal-WinGDK.pak").rename(game / "Mods/Pal-WinGDK.pak")
paths, data = scan(game)
names = [p["name"] for p in data["pak_mods"]]
check("still not listed as a mod there", "Pal-WinGDK" not in names, names)
check("reported as out of place", data["base_archive"]
      == [str(game / "Mods/Pal-WinGDK.pak")], data["base_archive"])
lines = palmods.restore_base_archive(paths)
check("Put it back moves it home",
      (paks / "Pal-WinGDK.pak").read_bytes() == b"base game pak"
      and not (game / "Mods/Pal-WinGDK.pak").exists(), lines)
check("and says so", any("Put Pal-WinGDK.pak back" in ln for ln in lines), lines)
check("nothing left to report", scan(game)[1]["base_archive"] == [])

check.section("switched off by an older version")
# 1.1.2 offered a switch on that row; switching it off renamed the file.
(paks / "Pal-WinGDK.pak").rename(paks / "Pal-WinGDK.pak.disabled")
paths, data = scan(game)
check("a .disabled base archive is reported",
      data["base_archive"] == [str(paks / "Pal-WinGDK.pak.disabled")],
      data["base_archive"])
palmods.restore_base_archive(paths)
check("and renamed back", (paks / "Pal-WinGDK.pak").is_file()
      and not (paks / "Pal-WinGDK.pak.disabled").exists())

check.section("putting it back never overwrites")
(game / "Mods/Pal-WinGDK.pak").write_bytes(b"a stray copy")
paths, _ = scan(game)
lines = palmods.restore_base_archive(paths)
check("the copy in Paks is kept",
      (paks / "Pal-WinGDK.pak").read_bytes() == b"base game pak", lines)
check("the stray copy is left alone", (game / "Mods/Pal-WinGDK.pak").is_file())
check("and it says why", any("already in" in ln for ln in lines), lines)
(game / "Mods/Pal-WinGDK.pak").unlink()

check.section("the main window")
(paks / "Pal-WinGDK.pak").rename(game / "Mods/Pal-WinGDK.pak")
root, pump, errors = hidden_tk()
import palmods_gui as G                    # noqa: E402
silence_dialogs(G)
app = G.App(root)
pump(0.6)


def texts(w):
    out, stack = [], [w]
    while stack:
        w = stack.pop()
        stack.extend(w.winfo_children())
        try:
            out.append(str(w.cget("text")))
        except Exception:
            pass
    return out


banner = [t for t in texts(app.warnbox) if "Pal-WinGDK.pak" in t]
check("a banner says the game won't start", banner and "won't start" in banner[0],
      banner)
check("the archive has no row", all(e["name"] != "Pal-WinGDK"
                                    for e in app._entries_cache))
app.restore_base_archive()
pump(0.3)
check("its button puts it back", (paks / "Pal-WinGDK.pak").is_file()
      and not (game / "Mods/Pal-WinGDK.pak").exists())
check("and the banner goes",
      not any("Pal-WinGDK.pak" in t for t in texts(app.warnbox)))
root.destroy()

check.finish(errors)
