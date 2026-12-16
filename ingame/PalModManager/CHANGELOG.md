# Changelog

## 1.2.0

**Language files**

- The app now comes in Chinese (Simplified), Japanese, Korean, Russian,
  Spanish, Portuguese (Brazil), German and French as well as English. These
  are early drafts not yet checked by native speakers. If a line reads
  wrong, fix it with Help translate and send the file in.
- The app can now be translated. All its text comes from a language file.
  English stays built in.
- A globe button at the top shows the language in use. Click it to pick
  another; the app restarts in it.
- The first time the app starts with a translation available, it asks which
  language you want. If Windows is set to a language there's a translation
  for, the app starts in it.
- **Load language file…** takes a `.json` file someone sent you, puts it in
  the right place and switches to it.
- **Help translate…** opens a Translate window: pick your language, then
  type a translation under each English line and press Enter. It saves as
  you go, warns about a missing `{placeholder}`, and **Show file** gives you
  the file to share. No files to copy or edit by hand.
- A translation that misses lines, or breaks one, falls back to English for
  those lines instead of failing.

## 1.1.4

**Blueprint mods in LogicMods aren't called "Wrong folder"**

- Some blueprint mods in `LogicMods` read "its contents say it belongs in
  ~mods, not LogicMods". They were in the right place. Many mods ship as
  three files (`.pak`, `.ucas`, `.utoc`), and the app only looked inside the
  `.pak`, which for these lists none of the mod's real files. It now reads
  the `.utoc` too, where the mod's ModActor shows it's a blueprint mod.
- A mod that UE4SS's BPModLoaderMod picked up from `LogicMods` is never
  flagged: that's proof it's where it belongs.
- When the app can't see what's inside a pak, it no longer guesses. It says
  nothing rather than telling you to move a working mod.
- Installing a three-file blueprint mod sends it to `LogicMods` by the same
  check.

**Three-file mods no longer clash with each other**

- Mods that ship as `.pak`, `.ucas` and `.utoc` each carry a small index
  file of their own. The app counted it as a game file they all change, so
  every such mod "overrode" every other. It's ignored now. Real clashes are
  still found.

**"Didn't start" says why**

- For LogicMods mods, the app now reads all of BPModLoaderMod's log lines.
  A mod it loaded shows as working. One the game couldn't start shows as
  an error with the reason. One it skipped says so, and if BPModLoaderMod
  didn't run at all, that's what you're told, since then no LogicMods mod
  can start.

**Warnings you can read**

- Every note under a mod is now a full sentence on its own line that says
  what's wrong and what to do about it. Before, several were run together
  on one line in shorthand, like "X overrides 1 of its files (likely)".
- A clash between two mods now names the other mod, says which version the
  game uses, and what that means: "Changes the same game file as X, and the
  game probably uses X's version, so this mod may not fully work."
- A mod in the wrong folder says what kind of mod it is and exactly where to
  move it.
- Old releases say "Released over 2 years ago, so it may not work with the
  current version of Palworld" instead of "2y 5m old - may predate the
  current build".
- UE4SS errors are explained in plain words: a script error, a missing
  settings file, or a DLL Windows wouldn't load, each with what to try.

## 1.1.3

**The Game Pass game file is no longer listed as a mod**

- On Game Pass, 1.1.2 listed `Pal-WinGDK.pak` as a pak mod in the wrong
  folder. It isn't a mod: it's Palworld's own game data, the Game Pass
  version of `Pal-Windows.pak`, and it has to stay in `Pal\Content\Paks`.
  It's now hidden like the Steam one.
- **If you moved it, or switched it off, Palworld won't start.** The app now
  says so in a red banner and **Put it back** returns it to
  `Pal\Content\Paks` under its real name. It never overwrites a copy
  that's already there. If the button can't help, repair Palworld from the
  Xbox app.

## 1.1.2

**Xbox Game Pass installs are found**

- Palworld from Game Pass or the Microsoft Store wasn't recognised at all.
  Every folder you picked was "not a Palworld install", because the app only
  looked for `Pal\Binaries\Win64`. Game Pass builds keep the game in
  `Pal\Binaries\WinGDK` instead, and there's no `Win64` folder. Both are
  recognised now.
- On Game Pass, UE4SS and its mods go in `WinGDK`, next to the game: Install
  UE4SS, mod installs, Repair and the status banner all use it. A mod zip
  laid out for Steam (`Pal\Binaries\Win64\ue4ss\Mods\...`) still lands in
  the right place.
- Picking `XboxGames\Palworld` finds the `Content` folder below it, the same
  way picking `Win64` or a Steam library already worked.
- The app sees when the Game Pass version of Palworld is running, as it
  does for Steam: it asks you to close the game before installing UE4SS or
  restoring saves, and reads the results when you finish playing.
- On Game Pass, the in-game panel's zip still extracts under
  `Pal\Binaries\Win64`. Move the `PalModManager` folder to
  `Pal\Binaries\WinGDK\ue4ss\Mods`.

**Security**

- The exe now bundles Pillow 13.0.0, the image library it uses for icons,
  mod pictures and thumbnails. Pillow 12 had published security flaws in
  reading images, which a booby-trapped picture could use to crash the app or
  worse. All of them are fixed in 13.0.0. 1.1.1 and earlier carry the old
  version, so updating is recommended.

## 1.1.1

**License**

- From this version on, EZ Pal Mod Manager is © 2026 Hahnter, all rights
  reserved. Versions up to 1.1.0 were released under the MIT License, and
  copies of those keep it. The zip no longer includes a LICENSE file.
- Nothing else changed.

## 1.1.0

**Steam Workshop mods**

- Mods Palworld installs from the Steam Workshop (since v0.7) have their own
  group in the list, with their Workshop name, picture and page. They're
  switched the way the game's Options > Mod Management does it, by their line
  in `Mods\PalModSettings.ini`, and only while Palworld is closed. The app
  never moves, renames or deletes the game's copies of them: installs, Clean
  up and switches leave those alone, and uninstalling one means unsubscribing
  on Steam.
- UE4SS from the Workshop is recognised. Before, a game using only that one
  was told "UE4SS isn't installed", mods in it were "in an inactive UE4SS
  folder", and Install UE4SS would have added a second copy. Now its log is
  read, mods you put in it are listed as usual, and Install UE4SS explains
  instead.
- UE4SS set up by hand and from the Workshop at once is flagged: Palworld loads
  both, which can load mods twice or crash it. The banner explains how to keep
  one. Renaming the Workshop copy's `UE4SS.dll`, as some players do to switch
  it off, is recognised and not flagged.
- Workshop mods are checked like the rest: whether they started, dependencies
  that aren't subscribed or switched on, PalSchema mods without PalSchema, two
  items with one package name (the game loads only one), file conflicts with
  your paks, core blueprint replacements, hotkeys, and game updates. One
  switched on in the game's own menu reads *Starts next launch* until the game
  has run with it.
- Every mod switched off in Mod Management gets a banner with *Switch on*. A
  dedicated server whose settings name Workshop mods without saying which
  folder they're in gets *Choose folder…*.
- Shared modlists include Workshop mods with their pages, so a friend can
  subscribe to what they're missing.

**Installing UE4SS keeps your mods**

- Installing or updating UE4SS used to move your mods aside with the old
  UE4SS, into `ue4ss.pmm-old-<date>`, and the main list then showed only
  UE4SS's own mods. Now everything in `ue4ss\Mods` comes across to the new
  UE4SS at the same paths: your mods and their settings, PalSchema with its
  mods (on and off), BPModLoaderMod's `load_order.txt` (the release's copy
  lands beside it as `.new`), and which mods are on in `mods.txt` and
  `mods.json`. Mods the new release adds to those lists are added to yours.
  The install says what it kept.
- `ue4ss.pmm-old-<date>` still holds the whole old UE4SS, so you can go back
  to it, and removing it no longer removes your only copy of your mods.
- If installing UE4SS stops part way, the old one is put back as it was.
- **If your mods disappeared after installing UE4SS with 1.0.0**, they are in
  `Pal\Binaries\Win64\ue4ss.pmm-old-<date>\Mods`. **Clean up leftovers**
  now marks that folder *old UE4SS with mods* and names the mods in it that
  aren't installed. Copy those folders back into `ue4ss\Mods`.

**Uninstall removes only what it should**

- Uninstalling a mod from the game also deleted a dedicated server's copy, or
  the other way round. Install records are now kept per install, and an
  uninstall never deletes anything outside the game folder in use.
- Uninstalling a pak deleted the whole `~mods` or `LogicMods` folder when it
  was the last pak there, and otherwise said "kept ~mods: files remain that we
  did not install". Every pak shares those folders, so now just the pak goes.
- Uninstalling a PalSchema mod you had switched off removed nothing and said
  "0 files". It's now found in `PalSchema\disabled-mods` and removed.

**Mods that share a name**

- A hybrid mod's Lua and PalSchema halves often share a folder name, and were
  treated as one mod: switching off the PalSchema row switched off the Lua
  mod, and the install window showed one checkbox for both. Each half now has
  its own row, switch, checkbox and install record. They still share one page
  link, description and set of pictures.
- Install records saved by 1.0.0 are sorted by install and kind of mod the
  first time this version reads them. The original file is kept as
  `receipts-v1.json`.

**PalSchema mods**

- Updating a PalSchema mod while it was switched off left a copy in both
  `mods` and `disabled-mods`, and it could then be switched neither on nor
  off. The update now replaces the copy you have and keeps your settings.
- PalSchema mods follow *Turn on after installing*, like other mods. Before,
  they were always installed switched on.
- Where 1.0.0 already left two copies, installing the mod again removes the
  one that is exactly as installed. If both have changes, the install skips
  the mod and asks you to delete one.

**Your records survive a crash**

- Settings, mod sources, install records, profiles and build tracking are
  saved to a new file and swapped in whole, so a crash or power cut can't
  leave half a file. The version before is kept as `<name>.bak`. A file that
  won't read is never written over: it is kept as `<name>.corrupt-<time>` and
  the `.bak` is used instead. Before, one interrupted save could empty the
  whole file.
- UE4SS's `mods.txt` and `mods.json`, and settings saved from **Configure**,
  are written the same way.

**Errors are reported, not lost**

- If something goes wrong in the app, it says so and writes the details to
  `error.log` in the app's data folder. Before, a failing button just did
  nothing. *Copy details* puts the report on the clipboard for a bug report.
  Your home folder appears in it as `%USERPROFILE%`, so your Windows user name
  stays out of anything you share.

**Reading the list**

- A mod you switch on, or install switched on, reads *Starts next launch*
  until you play. Before, it read *Didn't start* straight away and counted
  as a problem, though the game hadn't run since it was switched on. One
  switched on while Palworld is running waits for the run after that one.
- "*X* overrides 1 of its files", not "1 of its file", and "Applied 1 change.
  It takes effect…", not "They take effect…".
- Counts agree with their verbs: "1 mod hasn't loaded", "1 mod here needs
  PalSchema", "1 file isn't part of a mod", "1 needs attention".

**Command line**

- `enable`, `disable` and `uninstall` accept `ue4ss:<name>`, `pak:<name>`,
  `palschema:<name>` and `workshop:<name>`. A plain name works as before unless two kinds of mod
  share it; then nothing is changed and the commands that pick each are shown.
- `uninstall` can remove PalSchema mods, and profiles saved from the command
  line include them. Profiles saved by 1.0.0 still load.

**Build**

- The exe is built without UPX compression, which antivirus programs flag
  far more often.

**For contributors**

- Each checkout of the repo keeps its test sandboxes in its own temp folder,
  so several worktrees can run the tests at once.
- The zip-slip test can now fail: a broken guard used to write outside the
  folder the test searched.
- The whole suite also passes on Linux, which is useful for CI.

## 1.0.0 - first public release

**It can set up UE4SS and PalSchema for you**

- **Install UE4SS** fetches the current Palworld build from Okaetsu's own
  GitHub releases and puts it in `Pal\Binaries\Win64`. It appears on the
  banner whenever UE4SS is missing, half-installed, or the flat official
  build that current Palworld mods don't load under, and under
  **… → Tools**. Nothing is downloaded until you read what it is and press
  the button; the window names the release, the file, its size and where it
  comes from first.
- Whatever UE4SS was there is kept as `ue4ss.pmm-old-<date>` rather than
  deleted, so you can put it back. Your mods and their settings are in
  `ue4ss\Mods` and are not touched. **Clean up leftovers** lists the old copy
  when you no longer want it.
- **Install PalSchema** does the same for PalSchema, which installs like any
  other mod. A banner offers it when you have PalSchema mods but not
  PalSchema.
- If GitHub can't be reached, the window says so and offers the release page
  so you can do it by hand. Downloads are checked for length and for actually
  being a zip; a UE4SS zip without `ue4ss\UE4SS.dll` in it is refused.
- This is the only part of the app that uses the network, it only ever talks
  to those two repositories, and it only runs when you press the button.

**Updating a mod keeps your settings**

- Install a newer version of a mod you've configured and your settings file
  stays as you left it. The version from the new download lands beside it as
  `<name>.new` so you can see what changed, and the install says which files
  were kept.
- A settings file you never edited is simply replaced, as before.
- The app now records what a mod shipped, which is how it tells your edits
  from the mod's own defaults.

**Warnings**

- A pak that replaces one of the game's core blueprints (the player
  character, controller, state, game mode) is flagged. These are the mods
  most likely to break or crash after a game patch, and two of them can
  never work together.

**Security hardening**

- Links open only if they are web pages. Before, a stored mod link was
  handed straight to Windows, so a program path or `file://` address in a
  shared modlist or registry would have run instead of opening a browser.
- Archive extraction now checks paths properly (a folder named `Win64evil`
  no longer passes as being inside `Win64`), refuses zip bombs and archives
  over 8 GB or 20,000 files, and stops a file that unpacks larger than its
  header claims. Whatever 7-Zip unpacks is checked afterwards, links included.
- Downloads are limited to GitHub over HTTPS, every redirect is checked,
  the file is verified against GitHub's published SHA-256, and a download
  larger than promised is stopped part way.
- Pictures added to a mod no longer keep their JPEG comment. Everything else
  (EXIF, GPS, XMP, C2PA, PNG text such as AI prompts) was already dropped by
  the re-encode; a test now proves all of it. Pictures claiming more than 64
  megapixels are refused.
- New `test_hardening.py` covers all of the above and fails if any tracked
  file ever contains invisible Unicode characters.
- README has a *Privacy and security* section.

**Fixes**

- Uninstalling a mod that had been updated left `enabled.txt` behind, and
  with it the mod's folder. The receipt now carries files forward across an
  update.
- Long text in dialogs ran off the right edge instead of wrapping.

## 0.8.0

**A look of its own**

- New palette: warm charcoal surfaces and one amber accent, reserved for Play,
  switches that are on, and the selected tab. Replaces the generic blue-grey
  dark theme.
- New app mark and window icon, an amber tile holding a switch. The previous
  icon, a sphere with a switch across it, looked too much like a Poké Ball.
- A header band like a game launcher: the mark, the title, one status line
  with a check or warning icon, and Install and Play buttons.
- Mod rows are separated by hairline dividers instead of sitting on cards.
  Each shows the switch, a thumbnail, the name, a quiet second line (source
  link and version), and the state as an icon plus a word. Rows that need
  attention get a warm tint.
- Icons are drawn by the app at 4× and scaled down, so they're sharp and
  consistent. They replace the emoji and symbols (  ＋ … ↗ ✕) used before.
  No icon files ship with the app.
- Titles and section headings use Bahnschrift, which ships with Windows 10 and
  11, so nothing is downloaded or bundled. Section headings are in sentence
  case instead of spaced capitals.
- Unapplied changes draw the switch as an amber outline instead of a purple
  track. Apply changes and Undo only appear in the footer when there's
  something to apply, instead of sitting there disabled.
- Tabs are underlined, and the Problems tab shows its count.
- A slim scrollbar drawn to match the theme replaces the bright white Windows
  one, in the list and in the UE4SS log.
- Every dialog gets the dark title bar and the app icon.

**Wording**

- No more "mod(s)" and "file(s)": counts read "1 mod" and "3 files". A test
  keeps it that way.
- Fewer em dashes; messages are short sentences ("Installed 2 mods. They load
  the next time you play.").

**Fixes**

- In Save backups, Restore was squeezed to "sto" by the text beside it.
- The SaveGames path in Save backups no longer wraps mid-folder.
- The test runner no longer crashes when a failure message contains a
  character the Windows console can't print.

## 0.7.0, unreleased

**Fixed: mods switched on in mods.txt showed as off**

- UE4SS keeps its list of mods to start in `mods.txt` or `mods.json`, and
  Palworld's UE4SS reads `mods.txt`. The app let `mods.json` override it, so a
  mod on in one and off in the other was shown as off while UE4SS started it
  every launch, and switching it off in the app changed nothing. Found on a
  real install with NoMoreHoldButton.
- The app now goes by the list the UE4SS log says it read (`mods.txt` when
  there's no log yet), marks mods where the two lists disagree, and toggles
  update both files. Rewriting `mods.txt` keeps its comments and its Windows
  line endings.

**Simpler main window**

- The line under the title is plain: which install, whether UE4SS is ready,
  and when you last played. Build numbers and UE4SS layouts only appear in the
  banners that need them.
- Rows show just the switch, the name, a link to the mod's page (when there is
  one) and its state. Type, folder and version moved to the mod's info window,
  and the "source unknown" tag is gone.
- Plain states: *working*, *didn't start*, *error*, *off*, *on*, *wrong
  folder*, *worked before update*.
- "UE4SS mods" is now "Script mods (UE4SS)".
- The … menu is down to seven entries: Refresh, Profiles, Save backups, Share
  modlist, Tools, Open folder and Switch install. Conflicts, the UE4SS log, load
  order, cleanup, the UE4SS check and New mod are under Tools. Profiles moved
  into the menu from the header.
- Unapplied changes are explained in the status bar ("1 change not applied
  yet (the purple switches), press Apply changes"), and Revert is now Undo.
- The Repair banner says what's wrong in plain words; the technical details
  stay in the Repair dialog.
- If Palworld has been uninstalled but its folder (mods, UE4SS) remains, the
  setup window says so, instead of just "not found".

## 0.6.1, unreleased

**Linking downloaded zips to their mod pages**

- The install window has an optional *Mod page* field. It fills itself in for
  Nexus downloads, from the file name. For CurseForge, *Paste link* takes the
  address you copied, and the window says when your clipboard already holds a
  Nexus or CurseForge link.
- The link is applied to every part of a hybrid mod, and the install summary
  confirms it ("Linked to its CurseForge page").
- Updating a mod from a newer zip prefills the link you added last time.
- *Install mod* accepts several files at once, as does dropping them on the
  exe. They open one at a time, without a dialog between each.
- CLI: `install <zip> --link URL`.
- Nothing is fetched from either site; only the address itself is read.

**Fixes**

- Updating a CurseForge-linked mod from a zip reset its source to "manual".
  A non-Nexus file name no longer overwrites a source you set.

## 0.6.0, unreleased

**Descriptions and pictures**

- Every mod has an info window with a picture gallery, a cover, a description,
  and its source details. Click a mod's name or its thumbnail to open it; the
  old Details window is gone.
- Add pictures by pasting a copied image, including with Ctrl+V; by picking
  files (PNG, JPEG, WebP, GIF or BMP); or with one click from images already in
  the mod's folder. Pictures are stored upright, at most 1920 px, and the same
  picture is only stored once.
- Paste a description copied from the mod page, or write your own. When a mod
  ships a README, the window offers it.
- Installing from a download keeps its README as the description and its
  pictures as the gallery, unless you've already written a description.
- Pasting a Nexus or CurseForge page address fills in the source and mod ID
  from the link alone.
- Mods with a picture get a thumbnail in the main list. Search matches
  description text.
- *Package for sharing* includes your description (`DESCRIPTION.md`) and
  pictures (`images/`, with the cover as `preview`). Installing that package
  brings them back, and the description you wrote beats a stock README.
- Uninstalling a mod moves its pictures to the Recycle Bin.
- No page is fetched from Nexus or CurseForge: both sites' terms forbid it.
  Pillow is now bundled, for image support.

## 0.5.0, unreleased

**Game-update safety**

- **Play** starts the game or server through Steam. When it closes the app
  rescans and opens a summary of the session: loaded, failed (with reasons),
  on-but-never-started. Sessions launched outside the app are noticed as well.
- **Save backups**: `SaveGames` is copied automatically the first time a mod
  setup is launched, with one-click restore that backs up the current saves
  first. Manual backups from **… → Save backups** or `palmods.py backup`.
- **Patch tracking**: the Steam build each mod last loaded on is remembered.
  A patch raises a banner listing mods not yet seen working on the new build;
  after playing, mods that worked before the patch and not after are named.
- **File conflicts**: overlapping assets between paks are found from their
  indexes, with the winner shown, certain when only one is a `_P` patch pak,
  *likely* when load order decides. Content paks without `_P` are flagged.
- **Hotkeys**: keys are read from `RegisterKeyBind` calls, `config.lua` tables
  and `[keys]`-style ini sections; clashes between enabled mods are flagged.
  On this install that found BaseDoorControl and PalInsightSettings both on F6
  and F7.

**UE4SS detection**

- The app no longer refuses to start when UE4SS isn't installed, pak mods
  don't need it. A banner explains what's missing.
- Detects a broken install (no `dwmapi.dll`), two installs at once, the flat
  3.0.1 layout, and a missing `MemberVariableLayout.ini`.
- `doctor` no longer reports "experimental layout missing" as a repairable
  fault on installs that simply use a different UE4SS.
- Installing a UE4SS or blueprint mod into a game without UE4SS warns first.

**Tools**

- Live **UE4SS log** viewer with Mods / Problems filters that ignore the
  startup offset dump.
- **Blueprint load order** editor for BPModLoaderMod's `load_order.txt`.
- **Clean up leftovers**: orphaned configs and IoStore files, empty mod
  folders, parked UE4SS copies, removed to the Recycle Bin.
- **Share modlist**: copy as text, export a file, compare against a friend's
  and stage the changes to match.
- **PalSchema mods** are listed and toggled.
- **Dedicated servers** are detected and can be switched to alongside the
  game; **… → Switch install**.
- CLI: `check`, `backup list|create|restore`, `export`.

**Fixes**

- Mouse-wheel scrolling only worked with the pointer over gaps between rows.
- Hotkey scanning results are cached per file; rescans went from ~130 ms to
  ~15 ms for that step.

## 0.4.0, unreleased

**The game folder is no longer hard-coded**

- Palworld is found automatically: every Steam library (via `libraryfolders.vdf`
  and the appid), Xbox Game Pass installs under `XboxGames\Palworld\Content`,
  and the usual loose locations. Pick between them, or browse, from
  **… → Change Palworld folder**.
- Browsing to the wrong-but-nearby folder now works: Win64, Paks, `steamapps`
  and the Steam library root all resolve to the install they belong to.
- Settings, registry, install receipts and profiles moved to
  `%LOCALAPPDATA%\PalModManager`. They used to be written next to the program,
  which in the released one-file build is a temp folder deleted on exit, so
  nothing the packaged app recorded actually survived. An existing
  `registry.json` is imported on first run.

**Installing mods**

- **Install mod** takes a `.zip`, `.7z`, `.rar`, a folder, or a bare `.pak`,
  works out what is inside, and shows where each piece will go before writing
  anything. One archive can hold several mods; each is listed and can be left
  out.
- Handles the layouts mods actually ship in: the mod folder itself, just its
  insides, or the full `Pal/Binaries/Win64/ue4ss/Mods/…` path. Paks are routed
  by reading their index (blueprint mods to `LogicMods`, content to `~mods`) 
  and the author's own folder choice wins when the archive states one.
  IoStore paks keep their `.ucas`/`.utoc` companions.
- Files that already exist are backed up as `.pmm-bak` rather than clobbered,
  and archive members that would escape the target folder are refused.
- Dropping a mod archive on the .exe, or opening one with it, goes straight to
  the installer.

**Where a mod came from**

- Every mod carries a source badge, **Nexus 3915**, **CurseForge**, **your
  mod**, which links to its page.
- Nexus fills itself in: their downloads encode the mod id, version and release
  date in the filename, so anything installed from one is recorded without
  being typed in.
- **Details…** on any mod to set or correct the source, id, version, page and
  notes by hand.

**Making and removing mods**

- **New mod** scaffolds a working UE4SS Lua mod, `Scripts/main.lua`, a README,
  and the `enabled.txt` UE4SS needs, switched on and ready to edit.
- **Package for sharing** zips one of your own mods laid out to extract
  straight into a Palworld install, the way Nexus mods are shipped.
- **Uninstall** deletes exactly the files an install wrote, tracked per mod.
  For anything installed before this app, it falls back to removing the mod's
  own folder or pak, and says so first.

**Turning mods on and off**

- Filter tabs (All / Working / Problems / Off) and a search box that also
  matches the source.
- **all on** / **all off** per group, applying to whatever the filter is
  showing.
- **Profiles**: save the current set of enabled mods under a name and restore
  it later. Loading one stages the changes for review rather than writing
  immediately.
- Staged changes show as a purple switch, can be reverted in one click, and now
  survive searching, filtering and a background rescan, they used to be
  silently discarded.
- A mod switched off after a session it loaded in reads as **off**, with a note,
  instead of claiming to be loaded.

**Fixes and polish**

- The Install, Setup, Details and Configure windows drew an empty body: the
  scroll container was packed incorrectly, so nothing inside it was ever shown.
- Those windows' buttons could be pushed off the bottom of the window.
- Checkboxes in the installer drew their tick in black on a dark background,
  so a ticked box looked empty.
- Searching no longer rebuilds every row, it hides and shows the ones already
  built, cutting a keystroke from ~360 ms to ~20 ms.
- The UE4SS conflict check hashes a DLL and was running on every repaint; it
  now runs only on a real refresh.
- Each mod's config files are found once per scan instead of once per row per
  repaint.
- Per-monitor DPI awareness and a dark title bar.
- CLI gained `path`, `install`, `uninstall`, `new`, `source` and `profile`.

## 0.3.1, unreleased

- Fixed content mods being wrongly reported as "wrong folder → LogicMods".
  Any pak with a path containing `Mods/` was treated as a blueprint mod, but
  plenty of content mods namespace their assets under `/Game/Mods/<author>/…`.
  Detection now requires an actual `ModActor` asset, the thing BPModLoaderMod
  looks for, or a mount point of `Content/Mods/<Name>/`. The old rule told
  people to move working mods out of the folder they belonged in.

## 0.3.0, unreleased

**Mod configuration**

- A **Configure** button on any mod that ships a config file, with real controls
  per setting (switches for booleans, fields for numbers and text) grouped by
  file and section.
- `key = value` files (`.ini`, `.txt`, `.cfg`) are edited line by line, so
  comments, ordering and formatting survive untouched.
- `.json` files are edited structurally; keys not being changed, and any nested
  structures, are left exactly as they were.
- `.lua` configs are code, so they are opened in the system editor rather than
  rewritten, a bad write there would break a working mod.
- Every save writes a `.bak` beside the original first.

## 0.2.0, unreleased

Reworked into a desktop app plus a read-only in-game panel. Toggling moved out
of the game, since UE4SS loads mods once at startup and an in-game switch could
never apply before a restart anyway.

**Desktop app (new)**

- `PalModManager.exe`, standalone, no Python required.
- Switch per mod, applied on demand; Apply is enabled only when something is
  actually pending.
- Search filter, live status from the last session, and colour-coded state.
- Warns about mods in the wrong folder, duplicate copies across folders, and
  mods in an inactive UE4SS folder that will never load.
- **Repair UE4SS** for the CurseForge conflict that silently reverts mods.
- Auto-refreshes as mods are added or removed, without discarding unapplied
  changes.

**Coverage**

- Scans all seven mod locations rather than three: three UE4SS roots and four
  pak folders, skipping any that don't exist.
- Toggles work in whichever folder a mod actually lives in.
- The base game archive is no longer listed as a mod.

**In-game panel**

- Now read-only. `F8` to show, arrows to scroll. Writes nothing during play.
- UE4SS mods are discovered live. Pak mods come from `modlist.txt`, because
  UE4SS's Lua API lists directories but not files.

**Fixes**

- Pak parsing handles legacy formats. Versions ≥ 10 use the path-hash index,
  earlier ones inline their entries, getting this wrong made working v3 and v8
  mods look broken.
- An empty `Win64\Mods`, which UE4SS recreates on every launch, is no longer
  reported as a conflict.
- Old pak formats are only flagged when the mod is also not confirmed loaded.

## 0.1.0, unreleased

First build: an in-game `F8` panel listing installed mods, with toggling by
number key. Superseded by 0.2.0 before release.
