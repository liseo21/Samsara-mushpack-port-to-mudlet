# InfernoMOO soundpack for Mudlet

A port of the InfernoMOO MUSHclient soundpack to Mudlet, made to work with
the NVDA screen reader. See [PLAN.md](PLAN.md) for how it was built and
[CHANGELOG.md](CHANGELOG.md) for each version.

## What it does
- All 560 soundpack triggers, with their sounds, area music and ambience.
- Volume keys (F5, F6, F7), saved between sessions.
- Music and ambience on or off on their own keys (Ctrl+Shift+M,
  Ctrl+Shift+A), and they can stay off in every area.
- Updates from inside Mudlet (`mud update`, Ctrl+Shift+Alt+U).
- Channel history with the same Alt keys as MUSHclient.
- Ctrl+1 to Ctrl+0 to read recent lines of output, and Ctrl+Shift keys to
  move through the output.
- Game text speech on and off (Ctrl+Shift+F12 or `tts`).
- Logging game output to a text file (Ctrl+Shift+L or `mud log`).
- The soundpack's aliases and numpad keys.

## Set up from a fresh start
You need Mudlet (4.19 or later) and Python (`py`) to build the package,
with the Python add-on soundfile (`py -m pip install --user soundfile`).
The soundpack's sounds are in this project's `sounds` folder.

1. **Build the package.** In this folder, run
   `py converter/build.py --with-sounds`. It makes
   `build\InfernoMOO-with-sounds.mpackage` (about 370 MB), with the sounds
   inside, and the small `build\InfernoMOO.mpackage` without them (for
   people who keep the sounds in their own folder). Add `--sounds FOLDER`
   to take the sounds from another folder. The first build takes a minute
   or two: Mudlet on Windows can't play the soundpack's .ogg sounds, so
   the build makes .mp3 copies (kept in `build\mp3` for next time), and
   the soundpack plays those.
2. **Make a Mudlet profile.** In Mudlet's profile window press New, and
   give it a name, server `moo.samsara-moo.com` and port `7999`. Leave
   secure connection off.
   - If the Connect button is hard to reach with NVDA, make a desktop
     shortcut that opens the profile straight away. In this folder run:
     `powershell -ExecutionPolicy Bypass -File tools\make_shortcut.ps1 -Profile NAME`
     (NAME is the profile's name; Samsara if you leave it out). It makes
     "Mudlet NAME" on the desktop. It uses Mudlet's launcher, so it keeps
     working after Mudlet updates. Then press Alt+C, or the toolbar's
     Connect, if it doesn't connect by itself.
3. **Install the soundpack.** Press Alt+O for the Package Manager, choose
   Install and give the full path of
   `build\InfernoMOO-with-sounds.mpackage`. NVDA reads "InfernoMOO
   soundpack ... loaded". Type `mud test` to hear a beep.
4. **Only with the small package:** set your sound folder, for example
   `mud sounds C:\path\to\Inferno`, then `mud test` to hear a beep. On
   Windows the folder needs .mp3 (or .wav) sounds; the soundpack plays
   `beep.mp3` when it's asked for `beep.ogg`, and warns you if the folder
   only has .ogg.
5. **Read the output with NVDA** (optional). Press Alt+P for Preferences
   and set the key that switches between the input line and the main
   window, for example Ctrl+Tab. Then that key moves you to the output,
   where you read with the arrows.

To update, type `mud update install` (see Updates below). Or by hand:
remove InfernoMOO in the Package Manager and install the new
`build\InfernoMOO.mpackage`. Your settings are kept either way.

## Help in Mudlet
Soundpack commands start with `mud`, for example `mud help`. The older
`inferno` start (`inferno help`) still works too.

`mud help` lists everything. For one part only, type `mud help`
and a topic: `sounds`, `history`, `lines`, `review`, `speech`, `log`, `keys`, `aliases` or
`settings`.

## Commands
| Command | What it does |
|---|---|
| `mud help` | List everything |
| `mud help TOPIC` | One part of the list: sounds, history, lines, review, speech, log, keys, aliases, settings |
| `mud sounds` | Say where the sound folder is, or that the package's sounds are in use |
| `mud sounds FOLDER` | Set the sound folder (remembered; comes before the package's sounds) |
| `mud sounds package` | Forget the set folder and use the sounds inside the package |
| `mud sounds missing` | List the soundpack's sounds that aren't in the folder |
| `mud sounds standins on`, `mud sounds standins off` | Play close matches for missing sounds, or stay silent (off at first) |
| `mud sounds even on`, `mud sounds even off` | Play every sound at about the same loudness, or at its own (off at first) |
| `mud test` | Play a test beep |
| `mud volume` | Say the general, music and ambience volumes |
| `mud volume KIND N` | Set general, music or ambience (g, m, a) to N, 0 to 100 (remembered) |
| `mud volume up` | Turn the chosen volume up by 5 (F6) |
| `mud volume down` | Turn the chosen volume down by 5 (F5) |
| `mud volume next` | Choose general, music or ambience volume (F7) |
| `mud speech`, or `tts status` | Say whether game text is read out |
| `mud speech toggle`, or `tts` | Game text speech on or off (Ctrl+Shift+F12) |
| `mud speech on` / `off`, or `tts on` / `tts off` | Turn game text speech on or off |

## Finding lines with no sound
Off at first. When on, every game line that no sound played for is saved,
once each, to `quiet_lines.txt` in the profile folder. Send the lines you'd
like sounds for, and they can be added (see `EXTRA_TRIGGERS` below).
Blank lines and lines the soundpack hides aren't saved.

| Command | What it does |
|---|---|
| `mud quiet on`, `mud quiet off` | Start or stop saving lines with no sound |
| `mud quiet` | Say whether it's on, and how many lines are saved |
| `mud quiet open` | Open the saved lines in a text editor |
| `mud quiet clear` | Empty the saved lines |

## Updates
New versions are published on this project's GitHub Releases page.
`mud update install` downloads the newest one and reinstalls the package
inside Mudlet, keeping your settings. It keeps your sounds too: they move
to the `InfernoMOO-sounds` folder in the profile, since reinstalling
deletes the package's own folder. It downloads the sounds (about 350 MB)
only if you have none, or the release has new ones.

| Key | Command | What it does |
|---|---|---|
| Ctrl+Shift+Alt+U | `mud update` | Check for a newer version |
| | `mud update install` | Download the newest version and reinstall it |
| | `mud update auto on`, `mud update auto off` | Check when Mudlet opens, and only tell you (off at first) |
| | `mud update auto` | Say whether it checks by itself |

### Publishing a release
`py tools/release.py` shows what it would publish and changes nothing.
`py tools/release.py --publish` runs the tests, then makes release
vVERSION with `InfernoMOO.mpackage` and `version.txt`. It stops if anything
isn't committed and pushed, or that release already exists. When the
sounds change, count `SOUNDS_VERSION` up in `converter/build.py`: the next
release then also makes a `sounds-N` release with the sounds zip. It needs
the GitHub command `gh`, signed in.

## Music and ambience on or off
Music and ambience each turn on and off on their own. `ss` turns both off.
Once you turn one off it stays off in every area, and after Mudlet
restarts, until you turn it on. To have it come back in the next area, as in
MUSHclient, type `mud music stay off` (or `mud ambience stay off`).

| Key | Command | What it does |
|---|---|---|
| Ctrl+Shift+M | `mud music toggle` | Music on or off |
| | `mud music on`, `mud music off` | Turn music on or off |
| | `mud music stay on`, `mud music stay off` | Music stays off in new areas (the first setting), or comes back |
| | `mud music` | Say whether music is on, and whether it stays off |
| Ctrl+Shift+A | `mud ambience toggle` | Ambience on or off |
| | `mud ambience on`, `mud ambience off`, `mud ambience stay on`, `mud ambience stay off`, `mud ambience` | The same for ambience |
| | `ss` | Music and ambience both off |

## Keys
| Key | What it does |
|---|---|
| F5 | Chosen volume down (`mud volume down`) |
| F6 | Chosen volume up (`mud volume up`) |
| F7 | Choose general, music or ambience volume (`mud volume next`) |
| Ctrl+Shift+M | Music on or off (`mud music toggle`) |
| Ctrl+Shift+A | Ambience on or off (`mud ambience toggle`) |
| Ctrl+Shift+Alt+U | Check for updates (`mud update`) |
| Shift+Enter | Sends `power` to the game |
| Ctrl+Shift+Enter | Sends `feint` to the game |
| Ctrl+Shift+F12 | Game text speech on or off (`mud speech toggle`, or type `tts`) |
| Numpad (Num Lock on) | 8 2 4 6 north, south, west, east; 7 9 1 3 nw, ne, sw, se; `-` up; `+` down; 0 look; 5 WHO; `/` inventory; `*` score; `.` hide |

The numpad keys only work with Num Lock on. With Num Lock off the keypad
stays free for NVDA's review cursor.

## Speech
Mudlet reads new game text through your screen reader itself (the
"Announce incoming text in screen reader" setting, on by default). The
soundpack doesn't change that; Ctrl+Shift+F12 or `tts` just turns it off
and on again, as MUSHclient's MushReader did. `tts on`, `tts off` and
`tts status` work too, without typing the soundpack's name. Soundpack messages and
channel history are still spoken while game text is off.

### Speech while you're in another window
Off at first. Mudlet only reads game text while it's the window in front.
With background speech on, the soundpack also reads it through NVDA while
you're in another window, as MUSHclient's MushReader did. It never reads
while Mudlet is in front, so nothing is read twice. If NVDA isn't running,
a Windows voice reads instead.

| Command | What it does |
|---|---|
| `mud background channels` | Read channel messages, pages and mail while Mudlet isn't in front |
| `mud background all` | Read all game text while Mudlet isn't in front |
| `mud background off` | Only read while Mudlet is in front (the first setting) |
| `mud background` | Say which |

It uses a small helper that comes with the package (`helper\speak.ps1`
and NVDA's `nvdaControllerClient32.dll`), which Mudlet starts with no
window and which ends when Mudlet closes.

### Substitutions
Off at first, from MUSHclient's MushReader. Change what NVDA says for a
line you see often, or silence it. While substitutions are on, the
soundpack reads game text instead of Mudlet (lines the soundpack hides are
never read); `mud subst off` gives the reading back to Mudlet.

| Command | What it does |
|---|---|
| `mud subst on`, `mud subst off` | Turn substitutions on or off |
| `mud subst` | Say whether they're on, and how many are saved |
| `mud subst add LINE==WORDS` | Say WORDS instead of LINE (the whole line, exactly as the game sends it) |
| `mud subst add LINE==!skip` | Don't read LINE at all |
| `mud subst remove LINE` | Remove a substitution |
| `mud subst list` | Read all substitutions |
| `mud subst clear` | Remove all substitutions |

If you ever remove the soundpack for good, type `mud subst off` first,
so Mudlet reads game text again.

### Stop speech when you press Enter
Off at first. When on, NVDA stops reading old text each time you send a
command, as MUSHclient's "interrupt on enter" did.

| Key | Command | What it does |
|---|---|---|
| Ctrl+Alt+Enter | `mud interrupt toggle` | Turn it on or off |
| | `mud interrupt on`, `mud interrupt off` | Turn it on or off |
| | `mud interrupt` | Say whether it's on |

## Channel history
Channel messages, pages and mail are kept per channel (and all together
in "all"), up to 1000 each, until you close Mudlet. They are read out
through your screen reader.

| Key | Command | What it does |
|---|---|---|
| Alt+Up / Alt+Down | `mud history prev` / `next` | Older / newer message |
| Alt+Page Up / Page Down | `mud history prev10` / `next10` | 10 messages older / newer |
| Alt+Home / Alt+End | `mud history first` / `last` | Oldest / newest message |
| Alt+Space | `mud history repeat` | Say the current message again |
| Alt+Left / Alt+Right | `mud history prevchannel` / `nextchannel` | Previous / next channel |
| Alt+1 to Alt+0 | `mud history 1` to `10` | Read the 1st to 10th newest; press twice quickly to copy, three times to paste into the input line |
| Alt+Shift+Space | `mud history copy` | Copy the current message |
| Alt+Shift+Enter | `mud history open` | Open the channel in a text editor |
| Alt+Shift+Left / Right | `mud history moveleft` / `moveright` | Move the channel in the list |
| Alt+Shift+Delete | `mud history delete` | Delete the channel's history |
| Alt+Shift+T | `mud history timestamps`, or type `timestamp` | Spoken times ("2 minutes ago") on or off |

## Recent lines
| Key | Command | What it does |
|---|---|---|
| Ctrl+1 to Ctrl+0 | `mud lines 1` to `10` | Read the 1st to 10th newest line of output (blank lines skipped); press twice quickly to copy, three times to paste into the input line |

## Reviewing the output
Move through the output line by line without leaving the input line.
Blank lines are skipped.

| Key | Command | What it does |
|---|---|---|
| Ctrl+Shift+U | `mud review prev` | Previous line |
| Ctrl+Shift+I | `mud review current` | Say the current line again |
| Ctrl+Shift+O | `mud review next` | Next line |
| Ctrl+Shift+Y | `mud review top` | Oldest line |
| Ctrl+Shift+N | `mud review bottom` | Newest line |
| Ctrl+Shift+H | `mud review where` | Say which line you're on |
| Ctrl+Shift+Space | `mud review select` | Start a selection; press again to copy from there to here |
| Ctrl+Shift+Alt+Space | `mud review selectspace` | The same, copied without line breaks |
| Ctrl+Shift+Alt+S | `mud review snapshot` | Open all the output in a text editor |

## Logging
Saves game output to a plain text file, one per session, named by date
and time, in the profile's `log` folder (for example
`%USERPROFILE%\.config\mudlet\profiles\Samsara\log`).

| Key | Command | What it does |
|---|---|---|
| Ctrl+Shift+L | `mud log` | Logging on or off |
| | `mud log on`, `mud log off` | Turn logging on or off |
| | `mud log auto on` | Start logging whenever Mudlet opens the profile (off at first) |
| | `mud log auto off` | Don't start logging by itself |
| | `mud log auto` | Say whether logging starts by itself |

## Soundpack aliases
| Type | What it does |
|---|---|
| `autotrack` | Autotracking on or off |
| `ss` | Music and ambience both off (see Music and ambience on or off) |
| `craft on`, `craft off` | Show or hide crafting progress lines |
| `sew`, `jew`, `guns`, `cook`, `chem` THING | `prep THING on` that skill |
| `elec` THING, `aero` THING | `prep THING on electron`, `on console` |
| `sel` THING | `select THING` |
| `fish` PLACE | `cast pole to PLACE` |
| `area` N | Set the area number (for testing) |
| `pr` CODE | Print the value of Lua CODE (for testing) |

## Settings
All kept between sessions:

| Setting | How to change it |
|---|---|
| Sound folder | `mud sounds FOLDER`, or `mud sounds package` for the sounds inside the package |
| Stand-ins for missing sounds | `mud sounds standins on`, `mud sounds standins off` (off at first) |
| Even volume | `mud sounds even on`, `mud sounds even off` (off at first) |
| Volumes | `mud volume`, or F5, F6, F7 |
| Spoken times in channel history | `mud history timestamps`, or Alt+Shift+T |
| Game text speech | `tts`, or Ctrl+Shift+F12 (Mudlet's own setting) |
| Start logging by itself | `mud log auto on`, `mud log auto off` (off at first) |
| Substitutions | `mud subst on`, `mud subst off` (off at first), and those you add |
| Stop speech when you press Enter | `mud interrupt on`, `mud interrupt off`, or Ctrl+Alt+Enter (off at first) |
| Save lines with no sound | `mud quiet on`, `mud quiet off` (off at first) |
| Music stays off once turned off | `mud music stay on`, `mud music stay off` (on at first) |
| Ambience stays off once turned off | `mud ambience stay on`, `mud ambience stay off` (on at first) |
| Check for updates when Mudlet opens | `mud update auto on`, `mud update auto off` (off at first) |
| Speech while you're in another window | `mud background channels`, `mud background all`, `mud background off` (off at first) |
| Clear the input line after each command | `mud clear on`, `mud clear off`; `mud clear` says which (Mudlet's own setting; off keeps your command, selected) |
| Show your sent commands in the output | `mud echo on`, `mud echo off`; `mud echo` says which (Mudlet's own setting) |
| Blank lines from the game | `mud blanks hide`, `mud blanks show`; `mud blanks` says which (Mudlet's own setting) |

## Not moved from MUSHclient
- MushReader's `tts_stop` and `ftts`.
- 29 sounds the soundpack asks for were already missing in MUSHclient,
  and are missing from the original soundpack on GitHub too. They are
  skipped quietly. `mud sounds missing` lists them, and
  `mud sounds standins on` plays a close match for all but one (drinking):
  a sound already in the soundpack, or one of the free (CC0) sounds in
  `sounds/extra`, trimmed short and levelled. `sounds/extra/SOURCES.txt`
  says where each came from; `py tools/prepare_extra.py` remakes them
  from the downloads in `new sounds\downloads`.

## Even volume
The soundpack's sounds were recorded at very different volumes: footsteps
are almost silent and some guns very loud. The package with sounds also
has a levelled copy of every sound (in `sounds/even`), made when it's
built. `mud sounds even on` plays those, so everything is about as loud
as everything else; your volume keys still work as before.
`mud sounds even off` goes back to each sound's own volume.

## For developers
- `mudlet/helpers.lua`: the Lua that runs in Mudlet (sounds, settings,
  commands, help).
- `mudlet/history.lua`: channel history.
- `mudlet/reader.lua`: substitutions (the soundpack's own reader).
- `mudlet/background.lua`: speech while you're in another window.
- `mudlet/quiet.lua`: saving lines with no sound (`mud quiet`).
- `mudlet/helper/`: its helper (`speak.ps1`, run by 32-bit PowerShell) and
  NVDA's 32-bit `nvdaControllerClient32.dll`, from the MUSHclient Samsara
  folder. Both go in every package's `helper` folder.
- `tools/make_shortcut.ps1`: makes the desktop shortcut for a profile.
- `mudlet/lines.lua`: recent lines (Ctrl+1 to Ctrl+0) and the review cursor.
- `converter/build.py`: builds the package (`--with-sounds` for the one
  with sounds inside). Its `EXTRA_TRIGGERS` list adds sounds for game lines
  the MUSHclient soundpack missed (for example a stairs sound for any
  going up or down stairs line without one, like "You head down the
  stairs."). They run after the soundpack's own triggers.
- `sounds/`: the soundpack's 568 sounds, copied from the MUSHclient
  soundpack (the same as olsonale/infernoMoo-soundpack on GitHub).
- `converter/convert.py`: turns the MUSHclient triggers and script in
  `inferno_moo.xml` into Mudlet ones.
- Run the tests: `py -m unittest discover -s converter/tests`
- `mushclient/`: the original MUSHclient files (`inferno_moo.xml`,
  `Inferno.MCL`, `channel_history.xml`, `MushReader.xml` and the rest),
  copies of the ones in the MUSHclient soundpack. If the soundpack
  changes there, copy `inferno_moo.xml` into `mushclient/` and build
  again.
