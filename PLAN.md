# Plan: move the InfernoMOO soundpack from MUSHclient to Mudlet

## Goal
Play InfernoMOO in Mudlet with the same sounds, keys and features as the
MUSHclient soundpack, working well with NVDA.

## What we are moving
- `inferno_moo.xml`: the soundpack. 560 triggers, 15 aliases, about 735
  sound plays (114 of them loop, for ambience and music). All Lua.
- `Inferno.MCL`: the world file. Server address, numpad keys, macros.
- `LuaAudio.xml`: plays the sounds (the soundpack calls it as `ppi.play`,
  `ppi.stop`, `ppi.slideVol`).
- `channel_history.xml`: channel history (the soundpack adds to it 57 times).
- `MushReader.xml`: screen reader speech.
- The other plugins came with MUSHclient and are not needed.

The sound files are not in this folder yet. They live in
`MUSHclient\worlds\inferno\` and need to be copied or pointed to.

## How it will work
- A **converter script** (Python, `converter/convert.py`) reads
  `inferno_moo.xml` and writes a Mudlet package
  (`build/InfernoMOO.mpackage`) that you import in one step.
- A **helper file** (`mudlet/helpers.lua`) goes inside the package. It gives
  Mudlet the old sound functions (`ppi.play`, `ppi.stop`, `ppi.slideVol`) and
  the old MUSHclient ones the triggers use (`Note`, `SetVariable`,
  `GetVariable`, `Execute`), built on Mudlet's own commands. This way the
  trigger code mostly carries over unchanged.
- The converter turns MUSHclient patterns into Mudlet ones: `*` wildcards
  become regex, `%1` becomes `matches[2]`, hidden lines are hidden with
  `deleteLine()`.
- Tests for the converter use Python's built-in test tools, so nothing needs
  installing.
- Every hotkey also gets a typed command, and `inferno help` lists them all.
- New behaviour is a setting, off by default, where there is a choice.

## Versions
Each version ends with a short checklist to try with NVDA.

### v0.1: Sound helper and sound folder (confirmed with NVDA, 2026-12-06)
- Package imports into Mudlet.
- Setting for where the sound files are, with a command to show and change it.
- `inferno test` plays a beep.
- Checklist: import the package, set the folder, hear the beep, NVDA reads
  the messages.

### v0.2: Triggers with sounds (confirmed with NVDA, 2026-12-06)
- Converter turns all 560 triggers into Mudlet triggers, in MUSHclient's
  order. The group name is shown at the start of each trigger's name
  (areas, combat, guns, moves and so on).
- Like MUSHclient, only the first matching trigger runs on a line unless it
  says "keep evaluating".
- Sounds play on game events. Hidden lines stay hidden.
- Area music and ambience already start and stop with the area triggers.
- Checklist: walk around, fight, use a channel; hear the right sounds; no
  errors.

### v0.3: Ambience and music (confirmed with NVDA, 2026-12-06)
- Area changes stop only the looping sounds, never stacking them.
- Volume slides (`ppi.slideVol`) restart the loop at the new volume with a
  fade-in.
- `inferno volume` command to hear and set the three volumes.
- Checklist: move between areas; ambience changes and does not stack up.

### v0.4: Volume keys (confirmed with NVDA, 2026-12-06)
- F5 / F6 change volume, F7 picks which (general, music, ambience).
  Volumes are saved between sessions.
- Commands for the same: `inferno volume down`, `inferno volume up`,
  `inferno volume next`.
- Shift+Enter (power) and Ctrl+Shift+Enter (feint); typing `power` or
  `feint` does the same.
- Checklist: change each volume by key and by command; restart Mudlet and
  check they are kept.

### v0.5: Aliases, numpad and world setup (confirmed with NVDA, 2026-12-06)
- The 14 aliases (craft, cook, fish, guns, `autotrack` and others).
- Numpad keys for movement, `look`, `WHO`, inventory, score, up, down
  (Num Lock on only, to leave NVDA's review keys alone).
- Connection to moo.samsara-moo.com port 7999: already in your Mudlet
  profile.
- Checklist: connect; walk with the numpad; try each alias.

### v0.6: Channel history (confirmed with NVDA, 2026-12-07)
- Keep a history of each channel, with keys and commands to read back
  through it, one message at a time, read by NVDA.
- Same keys as MUSHclient's channel_history plugin: Alt+Left / Alt+Right
  for the channel, Alt+Up / Alt+Down for messages, Alt+Page Up / Page Down
  (10 at a time), Alt+Home / Alt+End, Alt+1 to Alt+0 for the last ten,
  Alt+Space to repeat, plus the copy, move and delete keys.
- Checklist: get some channel messages; read back through them by key and
  by command.

### v0.7: Speech (confirmed with NVDA, 2026-12-07)
- Mudlet already reads game text with NVDA, so the speech setting is
  Mudlet's own "Announce incoming text in screen reader" (left as it is).
- Ctrl+Shift+F12, `tts` (with on, off, status), and
  `inferno speech on/off/toggle` turn it on and off, as MushReader did.
- Not moved yet: MushReader's substitutions, `tts_stop` and `ftts`.
- Checklist: turn it off, silence; turn it on, hear messages.

### v0.8: Help and tidy-up (confirmed with NVDA, 2026-12-07)
- `inferno help` lists every command, key and setting, in parts;
  `inferno help TOPIC` reads one part.
- `README.md` explains install, setup and use.
- Checklist: read the help with NVDA; follow the README from a fresh start.

### v0.9: Recent lines (Ctrl+1 to Ctrl+0) (confirmed with NVDA, 2026-12-07)
From MUSHclient's `output_functions.xml` plugin. Mudlet has nothing
like it.
- Ctrl+1 to Ctrl+0 read the 1st to 10th newest line of output. Press twice
  quickly to copy, three times to paste into the input line (the same as
  Alt+1 to Alt+0 for channel history).
- Blank lines are skipped. If there's no such line, NVDA says "No line."
  (MUSHclient's bonk sound isn't in the sound folder.)
- Typed commands for the same: `inferno lines N` (1 to 10).
- Checklist: get some output; read, copy and paste lines by key and by
  command.

### v0.10: Review cursor for the output (confirmed with NVDA, 2026-12-07)
The rest of `output_functions.xml`: move through the output line by line
without leaving the input line.
- Ctrl+Shift+U previous line, Ctrl+Shift+I current line, Ctrl+Shift+O next
  line, Ctrl+Shift+Y top, Ctrl+Shift+N bottom, Ctrl+Shift+H "line N of M".
- Ctrl+Shift+Space starts a selection, and pressed again copies the lines
  between. Ctrl+Shift+Alt+Space copies them without line breaks.
- Ctrl+Shift+Alt+S opens the whole output in a text editor (snapshot).
- A typed command for each: `inferno review ...`.
- Not moved: the output notepad window (Mudlet doesn't have MUSHclient's
  notepads), clearing the output, and "interrupt on enter". Ask if needed.
- Checklist: get some output; move through it, select and copy, open the
  snapshot.

### v0.11: Logging (confirmed with NVDA, 2026-12-07)
- Ctrl+Shift+L and `mud log` (on, off) turn Mudlet's own logging on or
  off, since its log button is hard to reach with NVDA.
- Setting, off by default: `mud log auto on` starts logging whenever the
  profile opens.
- Checklist: log a little, find the text file; try the auto setting.

### v0.12: Stop speech when you press Enter (confirmed with NVDA, 2026-12-07)
From MUSHclient's output_functions ("interrupt on enter").
- Setting, off by default: when on, NVDA stops talking each time you send
  a command, so you don't hear the end of old text.
- `mud interrupt on`, `mud interrupt off`, `mud interrupt` (says which),
  and Ctrl+Alt+Enter to turn it on or off, as in MUSHclient.
- Needs checking: whether Mudlet can silence NVDA from a script (an empty
  announcement may do it). If it can't, say so and drop this version.
- Checklist: turn it on; send a command during long text, speech stops;
  turn it off, speech carries on.

### v0.13: Samsara shortcut that survives Mudlet updates (confirmed with NVDA, 2026-12-07)
- The "Mudlet Samsara" desktop shortcut points at Mudlet 4.19's own
  folder (`app-4.19.0`), which changes when Mudlet updates.
- Point it at Mudlet's launcher in `AppData\Local\Mudlet_64_` instead,
  if the launcher passes `--profile=Samsara` on; otherwise add a small
  script that finds the newest `app-*` folder and starts that.
- Add the steps to the README's setup, so it can be made again.
- Checklist: open Samsara with the shortcut; still works after a Mudlet
  update.

### v0.14: Substitutions (from MushReader) (confirmed with NVDA, 2026-12-07)
- Setting, off by default: when on, the soundpack reads game text itself
  instead of Mudlet's "Announce incoming text", so it can change lines.
- `mud subst add LINE==WORDS` reads WORDS instead of LINE; `!skip` as the
  words silences the line. `mud subst remove LINE`, `mud subst list`,
  `mud subst clear`, `mud subst on`, `mud subst off`. Saved between
  sessions, as MushReader did.
- Checklist: add a skip and a change for lines you see often; hear the
  change; turn it off and hear the old lines.

### v0.15: Missing sounds (confirmed with NVDA, 2026-12-07)
33 sounds the soundpack asks for aren't in the sound folder. Checked the
original soundpack on GitHub (olsonale/infernoMoo-soundpack, last changed
2021, and its 5 forks and 1 pull request): it has the same 569 files and
is missing the same sounds, so there's nothing to download.
- `mud sounds missing` lists them.
- Setting, off by default: `mud sounds standins on` plays a close match
  from the folder instead of silence. Likely matches:
  - `steps.pipe.ogg` (a typo) -> `steps/pipe.ogg`
  - `items/beltloop.ogg` and `inv/belt.ogg` -> `inv/beltloop.ogg`
  - `steps/hall/stairs.ogg` -> `steps/stairs.ogg`
  - `steps/sludge.ogg` -> `player/sludge.ogg`
  - `steps/struggle water.ogg` -> `steps/struggle.ogg`
  - `inv/cig_smoke.ogg` -> `inv/smoke.ogg`
  - `inv/switch.ogg` -> `inv/button.ogg`
  - `computer/button.ogg` -> `computer/1.ogg`
  - the rest: none close; they stay silent.
- Some of the 33 may be built from parts at run time and not really
  missing (`howl.ogg`, `laugh.ogg`, `power.ogg`); check those first.
- Checklist: list the missing sounds; turn stand-ins on and hear one
  (walk up stairs in a hall); turn them off.

### v0.16: Sounds inside the package (confirmed with NVDA, 2026-12-07)
So the soundpack installs in one step, with no sound folder to set.
- A second package, `build\InfernoMOO-with-sounds.mpackage`, made by
  `py converter/build.py --with-sounds`. It holds the 568 sound files
  (about 155 MB) as well as the scripts. The small package stays as it
  is, for people who keep their sounds elsewhere.
- Mudlet unpacks a package's files into the profile, in an `InfernoMOO`
  folder. When no sound folder is set, the soundpack uses that folder by
  itself and says so. A sound folder you set with `mud sounds FOLDER`
  still wins, so nothing changes for you unless you choose to.
- `mud sounds` says which folder is in use: yours or the package's.
  `mud sounds package` switches back to the package's sounds.
- Not done: copying stand-in sounds under the missing names. v0.15's
  `mud sounds standins on` already covers it, as a choice.
- Needs checking: that Mudlet installs a package this big without
  trouble, and how long it takes.
- Checklist: in a new profile, install the big package; `mud test` beeps
  with no folder set; `mud sounds` says it's using the package's sounds.

### v0.17: Input line and screen options (confirmed with NVDA, 2026-12-07)
Mudlet keeps your command in the input line, selected, after you press
Enter. Its settings for this and a few related things are hard to reach
with NVDA, so give them `mud` commands. Each uses Mudlet's own setting
(`setConfig`), so it's kept in the profile, and nothing changes until you
use the command.
- `mud clear on`, `mud clear off`, `mud clear`: empty the input line after
  each command, or keep it selected (Mudlet's "autoClearInputLine").
- `mud echo on`, `mud echo off`, `mud echo`: show your sent commands in the
  output, or not (Mudlet's "showSentText").
- `mud blanks hide`, `mud blanks show`, `mud blanks`: hide blank lines from
  the game, or show them (Mudlet's "blankLinesBehaviour").
- `mud help settings` lists them; NVDA says the new state each time.
- Checklist: turn clearing on, send a command, the input line is empty;
  turn it off, the command stays selected; same for echo and blanks;
  restart Mudlet, the settings were kept.

### v0.18: Sounds play in Mudlet on Windows (confirmed with NVDA, 2026-12-08)
Found while testing v0.17: no sound ever played. Mudlet on Windows uses
Windows' own player, which plays .wav and .mp3 but not .ogg, and every
soundpack sound is .ogg (Mudlet's other player, FFmpeg, didn't help).
- `py converter/build.py --with-sounds` turns each .ogg into an .mp3 (with
  the Python add-on soundfile) and puts the .mp3 files in the package. The
  copies are kept in `build\mp3`, so later builds are quick.
- The soundpack still asks for `.ogg` names; it plays the `.mp3` copy when
  there is one, also for stand-ins and `mud sounds missing`.
- Setting a folder of .ogg sounds on Windows says they can't play there,
  and suggests `mud sounds package`.
- Volume 0 is silent (Mudlet played volume 0 sounds anyway).
- Turning music down stops the old loop (stopped by tag, not key).
- Stairs sound for any going up or down stairs line without its own sound,
  such as "You head down the stairs." (`EXTRA_TRIGGERS` in build.py, run
  last).
- Checklist: install the new big package; `mud sounds package`; `mud test`
  beeps; walking and channels make sounds.

### v0.19: Speech while you're in another window (confirmed with NVDA, 2026-12-08)
- Built: Mudlet 4.19 has no focus event, and its Lua can't load NVDA's
  file, so a helper (`mudlet/helper/speak.ps1`, 32-bit PowerShell, started
  by Mudlet's `spawn` with no window) checks the front window and speaks
  through `nvdaControllerClient32.dll` (from the MUSHclient folder, no
  download), or a Windows voice without NVDA. `mud background voice` wasn't
  needed.
NVDA probably only reads Mudlet's text while Mudlet is the window in
front (Mudlet sends it as notifications, which NVDA ignores from other
windows). MUSHclient's MushReader spoke everywhere. First test this: page
yourself while in another window and listen.
- Setting, off by default: `mud background off`, `mud background
  channels` (channel messages, pages and mail only), `mud background all`
  (all game text). `mud background` says which. Only speaks while Mudlet
  isn't in front, so nothing is read twice.
- Two ways to speak, to try in this order:
  1. Talk to NVDA directly, as MushReader did, through NVDA's controller
     program file. Needs the 64-bit `nvdaControllerClient.dll` from
     NVDA's site (the MUSHclient copy is 32-bit): ask before downloading.
     Then check that Mudlet's Lua can load it.
  2. If that can't work: Mudlet's own speech (`ttsSpeak`), a Windows
     voice, not NVDA's. Add `mud background voice` to pick it.
- Needs checking: how the soundpack can tell Mudlet isn't in front
  (Mudlet's focus events, if it has them).
- Checklist: set it to channels; go to another window; get a page; hear
  it; come back, nothing is read twice; set it off, silence.

### v0.20: Find lines with no sound (confirmed with NVDA, 2026-12-08)
So silent game lines (like "You head down the stairs." was) can be found in
bulk instead of one at a time.
- Setting, off at first: `mud quiet on` saves each game line that no sound
  played for to `quiet_lines.txt` in the profile, once each (no repeats).
  Lines the soundpack hides and blank lines are skipped.
- `mud quiet off` stops; `mud quiet` says whether it's on and how many lines
  are saved; `mud quiet open` opens the file in a text editor; `mud quiet
  clear` empties it.
- Then send the file (or the lines you want sounds for), and they go into
  `EXTRA_TRIGGERS`.
- Checklist: turn it on, walk about, `mud quiet` counts lines; open the file,
  lines with sounds (like stairs) aren't in it; turn it off, the count stops.

### v0.21: Music and ambience on their own keys (confirmed with NVDA, 2026-12-08)
Found while playing: `ss` stopped music and ambience, but the next area
started them again.
- Ctrl+Shift+M music on or off, Ctrl+Shift+A ambience on or off
  (`mud music toggle`, `mud ambience toggle`); `mud music on`, `off`, and
  `mud music` to say which; the same for ambience. `ss` turns both off.
- Settings, off at first: `mud music stay on`, `mud ambience stay on`. Once
  turned off, that kind stays off in new areas and after a restart, until
  turned on.
- Volume changes don't start music or ambience that's off.
- Checklist: each key turns only its own sound off and on; with stay off
  they come back in the next area; with stay on they stay off across areas,
  volume changes and a restart.

### v0.22: Updater (confirmed with NVDA, 2026-12-08)
So new versions install from inside Mudlet instead of by hand.
- New versions go on the GitHub repository's Releases page
  (liseo21/Samsara-mushpack-port-to-mudlet, public). Each release has the
  small package (no sounds) and a version file; the sounds go in their own
  file, only when they change (the package with sounds is 176 MB, too big
  for the repository itself).
- A script (`tools\release.py`) builds and makes the release. It only
  publishes with `--publish`; without it, it shows what it would do. It
  runs the tests and stops if anything isn't committed and pushed.
- Uninstalling a package deletes its folder in the profile, sounds and
  all, so the updater moves the package's sounds to `InfernoMOO-sounds`
  in the profile first (after stopping sounds and the speech helper, so
  no files are in use). The soundpack uses that folder when the package
  has no sounds of its own.
- Mudlet's downloads follow redirects (checked in Mudlet's source), so
  GitHub's release links work; `installPackage` needs a file on disk, so
  the package is downloaded first.
- `mud update` (Ctrl+Shift+Alt+U) checks for a newer version and says which.
- `mud update install` downloads it and reinstalls the package inside
  Mudlet, keeping settings; it fetches the sounds too only if they changed.
- Setting, off at first: `mud update auto on` checks when Mudlet opens and
  only tells you; it never installs by itself.
- Checklist: with an older version installed, `mud update` names the new
  one; `mud update install` reinstalls it and NVDA reads the new version
  loaded; settings are kept; with auto on, reopening Mudlet says an update
  is ready.


### v0.23: Missing sounds found, and even volume (confirmed with NVDA, 2026-12-08)
- Free CC0 sounds from BigSoundBank (downloads in `new sounds\downloads`,
  not in git) for 12 missing sounds; Kenney's CC0 packs were wanted too,
  but its site refuses downloads from scripts and the browser. The
  soundpack's own stab, flesh crunch and grunt cover three more. Only
  player/drink is left (no clear gulp found).
- `tools\prepare_extra.py` trims silence, cuts each to at most 2.5 s with
  a fade, levels it, and writes `sounds/extra` and its SOURCES.txt.
- Stand-ins for names built while playing (monster cackles and power-ups)
  are in their own table, since they aren't in the sound list.
- Even volume: the build makes a levelled copy of each sound under
  `sounds/even` (loud part at -20 dB, peaks kept under -1 dB). Most sounds
  went from a 15 dB spread to 4 dB. Setting `mud sounds even on`, off at
  first. SOUNDS_VERSION is 2, so the updater fetches the new sounds.
- Checklist: even on and off, music carries on, volume keys work, only
  drink is missing with stand-ins on, new sounds heard in play.
### v0.24: Music and ambience stay off (confirmed with NVDA, 2026-12-08)
Found while playing: the music key only stopped music until the next area.
- Staying off is now the first setting: once turned off (key, command or
  `ss`), music or ambience stays off in new areas and after a restart.
  `mud music stay off` / `mud ambience stay off` bring back the old way.
- Checklist: the key keeps music off across areas; pressing it again brings
  it back; stay off makes it come back in the next area.

### v0.25: Better stand-in sounds from Kenney (confirmed with NVDA, 2026-12-08)
- You downloaded Kenney's UI, RPG, Casino and Impact packs (CC0); they're
  unpacked in `new sounds\downloads\kenney\unpacked` (not in git).
- `tools\prepare_extra.py` now takes Kenney files, and can mix several
  into one (shrapnel is four metal hits). weapon_ready, payment and
  shrapnel swapped; new switch and computer_button for inv/switch and
  computer/button. No gulp in any pack, so player/drink is still missing.
- SOUNDS_VERSION is 3, so the updater fetches the new sounds.
- Checklist: the five sounds heard in play, short and even with the rest.


## Setup found
- Mudlet 4.19.0 is installed at
  `%LOCALAPPDATA%\Mudlet_64_\app-4.19.0\Mudlet.exe`.
- Mudlet profile "Samsara" (moo.samsara-moo.com port 7999, Ctrl+Tab
  switches between input and output). Open it with the "Mudlet Samsara"
  desktop shortcut (Mudlet's launcher with `--profile=Samsara`, made by
  `tools\make_shortcut.ps1`), since the profile window's Connect button
  is hard to reach with NVDA.
- Sound files: `sounds/` in this project (copied from the MUSHclient soundpack)
  (569 files, 155 MB). This copy matches the files in this folder.
- About 29 (a closer count: 33) sounds the soundpack asks for are missing
  from both MUSHclient copies and from the original on GitHub (see v0.15) (for example `inv/belt.ogg`, `computer/button.ogg`), and one name
  has a typo (`steps.pipe.ogg`). They were already missing in MUSHclient.
  The converter will list them; missing sounds are skipped quietly.

## Open questions
- None. (The original MUSHclient files moved into `mushclient\` in v0.8.)
