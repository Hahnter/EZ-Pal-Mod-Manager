#!/usr/bin/env python3
"""Capture the main window with every kind of problem note, to check that
they read well. Not a test (run_all.py only runs test_*.py).

    python tests/preview_notes.py OUT.png

Uses the test sandbox, so it never touches a real install. A window appears
on screen for a few seconds while it is captured.
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from helpers import fake_pak, lua_mod, make_game, sandbox, ue4ss_log, use_game  # noqa: E402

SB = sandbox("preview-notes")
import palregistry, palsafety                  # noqa: E402

OUT = Path(sys.argv[1])
game = use_game(make_game(SB, binaries="WinGDK"))
gdk = game / "Pal/Binaries/WinGDK"
paks = game / "Pal/Content/Paks"
logic, tilde = paks / "LogicMods", paks / "~mods"


def iostore(folder, stem, names):
    fake_pak(folder / f"{stem}.pak", "../../../", ["Pal/AssetRegistry.bin"])
    (folder / f"{stem}.ucas").write_bytes(b"\0" * 64)
    (folder / f"{stem}.utoc").write_bytes(
        b"-==--==--==--==-" + "\0".join(names).encode() + b"\0")


# The commenter's three blueprint mods: one loaded, one failed, one skipped.
iostore(logic, "HatchLongPressTime_P", ["Mods", "HatchLongPressTime", "ModActor.uasset"])
iostore(logic, "MHGameSetting_P", ["Mods", "MHGameSetting", "ModActor.uasset"])
iostore(logic, "RegenAmmo_P", ["Mods", "RegenAmmo", "ModActor.uasset"])
palregistry.set_entry("HatchLongPressTime_P", source="nexus", name="HatchLongPressTime_P",
                      version="0.2.5.4", released="2024-07-01", kind="pak",
                      url="https://www.nexusmods.com/palworld/mods/343")
# Two content paks changing the same texture, and one in the wrong folder.
fake_pak(tilde / "BrightSky_P.pak", "../../../", ["Pal/Content/Sky/T_Sky.uasset"])
fake_pak(tilde / "zNightSky_P.pak", "../../../", ["Pal/Content/Sky/T_Sky.uasset"])
fake_pak(tilde / "FastHatch_P.pak", "../../../",
         ["Pal/Content/Mods/FastHatch/ModActor.uasset"])
lua_mod(gdk / "ue4ss/Mods", "PalMiniMap", extra={"config.ini": "[keys]\nmenu = F5\n"})
ue4ss_log(gdk / "ue4ss/UE4SS.log", ["PalMiniMap"], extra=[
    "[BPModLoaderMod] Loading mod: HatchLongPressTime_P",
    "[BPModLoaderMod] Loading mod: MHGameSetting_P",
    "[BPModLoaderMod] ModClass for 'MHGameSetting_P' is not valid",
])

import tkinter as tk                           # noqa: E402
from PIL import ImageGrab                      # noqa: E402

palsafety.game_running = lambda g: False
import palmods                                 # noqa: E402
palmods.doctor = lambda fix=False: ([], [])
import palmods_gui as G                        # noqa: E402

G._dpi_aware()
root = tk.Tk()
root.tk.call("tk", "scaling", 96 / 72)
app = G.App(root)
root.geometry("1040x1000+0+0")


def pump(seconds):
    end = time.time() + seconds
    while time.time() < end:
        root.update()
        time.sleep(0.01)


pump(2.5)
root.attributes("-topmost", True)
root.lift()
root.event_generate("<Motion>", warp=True, x=root.winfo_width() - 4,
                    y=root.winfo_height() - 4)
pump(0.6)
x, y = root.winfo_rootx(), root.winfo_rooty()
img = ImageGrab.grab(bbox=(x, y, x + root.winfo_width(), y + root.winfo_height()))
img.save(OUT)
print("wrote", OUT, img.size)
root.destroy()
