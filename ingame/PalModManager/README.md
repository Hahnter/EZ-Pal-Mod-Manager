# EZ Pal Mod Manager

See every mod you have installed, turn them on or off, and get told when one is
in the wrong folder, without hand-editing files.

Two parts, and you can use either on its own:

- **EZPalModManager.exe**: the desktop app. Where you turn mods on and off.
- **In-game panel**: press `F8` in Palworld for a read-only list of what's active.

Toggling lives outside the game because UE4SS loads mods once at startup. A
switch flipped mid-session could not take effect until you restarted anyway, so
the natural place to change things is before you launch.

## The desktop app

Run `EZPalModManager.exe`. No install, no Python, nothing to configure, it finds
Palworld and reads your mods.

- A switch per mod. Hit **Apply changes**, then start the game.
- **Search** to filter a long list.
- Live status from the last session: `loaded`, `not loaded`, `failed to load`,
  `disabled`.
- Warnings for mods in the wrong folder, duplicates across folders, and mods
  sitting in an inactive UE4SS folder that will never load.
- **Repair UE4SS**: fixes the conflict that happens when the CurseForge app
  reinstalls its own UE4SS over an experimental build and silently reverts your
  mods.
- The list updates by itself as mods are added or removed.

## Configuring mods

Mods that ship a config file get a **Configure** button. Settings appear as real
controls (switches for on/off values, fields for numbers and text) grouped by
file and by section.

| Format | Handling |
|---|---|
| `.ini`, `.txt`, `.cfg` (`key = value`) | Edited in place; comments and layout preserved |
| `.json` | Edited structurally; untouched keys and nesting preserved |
| `.lua` | Opened in your editor. It is code, so it isn't rewritten |

Every save writes a `.bak` beside the original first, and only the lines you
changed are touched. Config changes apply on the next launch, same as toggles.

Mods with their own in-game settings screen, Pal Insight on `F6`, PalMiniMap on
`F5`, are usually better configured there. This is for the ones that have no UI
of their own.

## Languages

The app comes in English, 简体中文 (Chinese), 日本語 (Japanese), 한국어
(Korean), Русский (Russian), Español (Spanish), Português (Brasil),
Deutsch (German) and Français (French). The translations other than English
are drafts no native speaker has checked yet, and the language list marks
them that way. If a line reads wrong in your language, fix it with
**Help translate…** (below) and send the file in: corrections are welcome.

Click the **globe button** at the top of the app (it shows the language in
use, like "English"). Click a language in the list and the app restarts in it.
The first time the app starts with a translation available, it shows this list
by itself, and if Windows is already set to a language that has a translation,
the app starts in that one.

**Got a language file from someone?** Click the globe, then **Load language
file…**, and pick the `.json` file. The app puts it in the right place and
switches to it. Loading a newer copy of the language you're using updates it.

If you picked a language you can't read, the globe button is still at the top,
and the ⋯ menu keeps the English word "(Language)" beside the translated one.

### Translating the app

1. Click the globe, then **Help translate…**.
2. Pick your language from the list and click **Start translating**.
3. Each line of the app appears in English with a box under it. Type your
   translation and press **Enter** to save it and go to the next line. Keep
   anything in `{curly braces}` exactly as it is: the app puts a name or a
   number there, and it warns you if one goes missing.
4. Click **Use it now** to see the app in your language.

Your work saves as you go, so you can stop and continue later. Lines you skip
stay in English. **Only untranslated** hides the lines you've done.

To share your translation, click **Show file (to share)** and send that file
to the mod's author or post it on the mod page. It can then ship with the
next release, so everyone gets that language without loading anything.

## The in-game panel

| Key | Action |
|---|---|
| `F8` | Show / hide |
| `↑` `↓` | Scroll |
| `PageUp` / `PageDown` | Jump a screenful |

Green is enabled, grey is disabled. Read-only: use the desktop app to change
anything.

## What counts as a mod

Every folder Palworld can load one from. On Game Pass, read `WinGDK` for
`Win64`: that's where the game and UE4SS live there.

| UE4SS mods | Pak mods |
|---|---|
| `Pal/Binaries/Win64/ue4ss/Mods` | `Pal/Content/Paks/~mods` |
| `Pal/Binaries/Win64/Mods` | `Pal/Content/Paks/LogicMods` |
| `Mods/NativeMods/UE4SS/Mods` | `Pal/Content/Paks` |
| | `Mods` (game root) |

Types are shown as `lua`, `c++` or `pak`. UE4SS's own built-in mods are hidden,
and the base game archive (`Pal-Windows.pak` on Steam, `Pal-WinGDK.pak` on Game
Pass) is never listed as a mod. If it has been moved out of `Pal\Content\Paks`
or renamed `.disabled`, the app warns that Palworld won't start and offers to
put it back.

## How toggling works

Nothing is deleted. It flips exactly the switches you would by hand:

- UE4SS mods, creates or removes `enabled.txt`, and updates `mods.json`
- Pak mods, renames `Something.pak` to `Something.pak.disabled` and back

A mod turned off can always be turned back on, and the change is visible outside
the app if you would rather check yourself.

## Requirements

- Palworld 1.0, from Steam or Xbox Game Pass (PC)
- For the in-game panel only:
  [RE-UE4SS, experimental Palworld build](https://github.com/Okaetsu/RE-UE4SS/releases/tag/experimental-palworld)

The desktop app works with any layout, including stable UE4SS 3.0.1. The
in-game panel needs the experimental build, like most current Palworld mods.

## Installation

**Desktop app**, put `EZPalModManager.exe` anywhere and run it.

**In-game panel**, extract the archive into your Palworld folder so it lands at:

```
Pal\Binaries\Win64\ue4ss\Mods\PalModManager\
    enabled.txt
    Scripts\main.lua
```

On Game Pass the game lives in `XboxGames\Palworld\Content`, and the folder
is `Pal\Binaries\WinGDK` instead of `Pal\Binaries\Win64`. Move the
`PalModManager` folder across if the archive put it under `Win64`.

Delete that folder to uninstall.

## Known limitations

- **Toggles apply on the next launch.** A UE4SS limitation; no mod manager can
  work around it.
- The in-game panel reads pak mods from `modlist.txt`, which the desktop app
  writes. UE4SS's Lua API can list directories but not files, so pak mods are
  invisible from inside the game. Run the app once and the panel stays current.
- The panel attaches to Palworld's UI layout widget. If a patch renames it, `F8`
  logs `no UI layout widget found` rather than crashing.
- The in-game panel and the files the app writes for it stay in English. So do
  the shareable modlist text and the app's error log, so they read the same for
  everyone.

## Troubleshooting

`F8` does nothing? Check `Pal\Binaries\Win64\ue4ss\UE4SS.log` (`WinGDK` on
Game Pass) for lines starting
`[PalModManager]`. If the mod isn't mentioned, it isn't loading, confirm
`enabled.txt` exists in its folder and that you're on the experimental UE4SS.

Mods stopped working after using the CurseForge app? Open the desktop app and
press **Repair UE4SS**.

## Privacy

The app collects nothing and sends nothing about you. It only goes online
when you open the UE4SS or PalSchema install window, to ask GitHub for the
latest release and download it from there. Everything else, your settings
and any translation you make, stays in `%LOCALAPPDATA%\PalModManager` on
your PC. The name you type in the Translate window goes only into the file
you choose to share.
