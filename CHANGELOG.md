# Changelog

## v0.25: Better stand-in sounds from Kenney (confirmed with NVDA, 2026-12-08)
- Five stand-ins swapped for free (CC0) sounds from Kenney's packs:
  a monster readying a weapon is now a blade being drawn, paying is coins,
  shrapnel is a burst of metal bits, flicking a switch is a switch click,
  and pressing a computer button is a click. They play with
  `mud sounds standins on`, as before.
- The sounds changed, so `mud update install` downloads them once more.

### NVDA checklist
1. Run `py converter/build.py --with-sounds`. Remove InfernoMOO and
   install `build\InfernoMOO-with-sounds.mpackage`. NVDA reads "InfernoMOO
   soundpack 0.25 loaded".
2. Type `mud sounds standins on` if it isn't on already.
3. When you can, hear the new sounds in the game: pay for something, flick
   a switch, press a computer button, a monster readying a weapon, and
   shrapnel. Each is short and about as loud as the rest.

## v0.24: Music and ambience stay off (confirmed with NVDA, 2026-12-08)
- Ctrl+Shift+M, Ctrl+Shift+A, `ss`, `mud music off` and `mud ambience off`
  now keep the sound off in every area and after Mudlet restarts, until you
  turn it on again. `mud music stay off` (or `mud ambience stay off`) brings
  back the old way, where it comes back in the next area.

### NVDA checklist
1. Run `py converter/build.py --with-sounds`. Remove InfernoMOO and
   install `build\InfernoMOO-with-sounds.mpackage`. NVDA reads "InfernoMOO
   soundpack 0.24 loaded".
2. Turn music volume up (F7 to music, then F6). Press Ctrl+Shift+M: NVDA
   says music is off until you turn it on. Walk to another area: no music.
3. Press Ctrl+Shift+M again: music comes back.
4. Type `mud music stay off`, press Ctrl+Shift+M, and walk to another
   area: music comes back. Type `mud music stay on` to keep it off again.
5. Press Ctrl+Shift+A and walk about: ambience stays off too.

## v0.23: Missing sounds found, and even volume (confirmed with NVDA, 2026-12-08)
- Stand-ins for the rest of the missing sounds (all but drinking): free
  public-domain (CC0) sounds from BigSoundBank for the OOC channel,
  connecting, payments, a flashing alarm light, swings and whooshes, a
  monster readying a weapon, a robot falling, toxic puke, and monster
  power-ups and cackles; plus the soundpack's own stab, flesh crunch and
  female grunt for three more. Each is trimmed short (at most 2.5 s) and
  levelled to match the rest. They play with `mud sounds standins on`, as
  before.
- New setting, off at first: `mud sounds even on` plays a levelled copy of
  every sound, so footsteps aren't near silent and guns aren't too loud.
  `mud sounds even off` goes back. Music and ambience switch over at once.
- The package with sounds is now about 370 MB, since it carries both
  copies. `mud update install` downloads the new sounds once.
- Fix: sending a corp chat message (`[ BOTA ]: You say, ...`) now plays the
  corp sound and goes in the history, as other people's messages did. The
  same for your own messages on the corp rank channels (shopkeep, manager,
  holder, board), each with its channel's sound.
- Fix: the corp death sound now plays for corp names with spaces or dashes,
  not just one-word names.

### NVDA checklist
1. Run `py converter/build.py --with-sounds`. Remove InfernoMOO and
   install `build\InfernoMOO-with-sounds.mpackage`. NVDA reads "InfernoMOO
   soundpack 0.23 loaded".
2. Type `mud sounds even`: NVDA says it's off.
3. Walk about with even volume off, then type `mud sounds even on`. NVDA
   says it's on, and the music and ambience carry on. Walk again:
   footsteps are easier to hear, and loud sounds like doors and guns are
   gentler.
4. Turn the volume up and down with F5, F6, F7: it still works.
5. Type `mud sounds standins on`, then `mud sounds missing`: only one sound
   (player/drink) has no stand-in.
6. When you can, hear some of the new sounds in the game: the OOC
   channel, connecting, paying for something, a swing that misses.
7. Type `mud sounds even off`: sounds go back to their own volumes.
   `mud help sounds` lists the even commands.
8. Send a corp chat message with `c hello`: the corp sound plays.

## v0.22: Updater (confirmed with NVDA, 2026-12-08)
- `mud update` (Ctrl+Shift+Alt+U) checks this project's GitHub Releases
  page for a newer version. `mud update install` downloads the newest one
  and reinstalls the package inside Mudlet, keeping your settings.
- Your sounds are kept: before reinstalling they move to the
  `InfernoMOO-sounds` folder in the profile (reinstalling deletes the
  package's own folder). Sounds are downloaded only if you have none, or
  the release has new ones.
- New setting, off at first: `mud update auto on` checks when Mudlet opens
  and only tells you. It never installs by itself.
- `py tools/release.py --publish` publishes a release (it only previews
  without `--publish`). Sounds go in their own release, `sounds-1`, shared
  by later releases until the sounds change.

### NVDA checklist
1. Install `build\InfernoMOO-with-sounds.mpackage` by hand as before.
   NVDA reads "InfernoMOO soundpack 0.22 loaded".
2. Press Ctrl+Shift+Alt+U. With no release published yet, NVDA says it
   couldn't check. (After the first release: "You have the newest
   version, 0.22.")
3. After the first release is published, type `mud update install`.
   NVDA says it's downloading, then installing, then "InfernoMOO
   soundpack 0.22 loaded". Walk about: sounds still play, and your volumes
   and settings are the same.
4. Type `mud sounds`: it says it's using the sounds that came with the
   package (now kept in `InfernoMOO-sounds`).
5. Type `mud update auto on`, close and reopen Mudlet: nothing is said
   when there's no newer version. Type `mud update auto` to hear it's on,
   then `mud update auto off`.
6. `mud help update` lists the update commands.

## v0.21: Music and ambience on their own keys (confirmed with NVDA, 2026-12-08)
- Found while playing: `ss` stopped music and ambience, but the next area
  started them again.
- Ctrl+Shift+M turns music on or off, and Ctrl+Shift+A ambience
  (`mud music toggle`, `mud ambience toggle`). `mud music on`,
  `mud music off` and `mud music` too, and the same for ambience. `ss`
  turns both off.
- New settings, off at first: `mud music stay on` keeps music off in new
  areas, and after Mudlet restarts, until you turn it on. `mud ambience
  stay on` does the same for ambience. Off, they come back in the next
  area as before.
- Turning a volume up or down doesn't start music or ambience that's off.

### NVDA checklist
1. Run `py converter/build.py --with-sounds`. Remove InfernoMOO and
   install `build\InfernoMOO-with-sounds.mpackage`. NVDA reads "InfernoMOO
   soundpack 0.21 loaded".
2. Press Ctrl+Shift+M. NVDA says "Music stopped until the next area." The
   music stops but the ambience keeps playing. Press it again: "Music on."
3. Press Ctrl+Shift+A: only the ambience stops. Press it again to turn it on.
4. Type `ss`: both stop. Walk to another area: both come back.
5. Type `mud music stay on`, then press Ctrl+Shift+M. NVDA says music is
   off until you turn it on. Walk through a few areas: no music, ambience
   still plays.
6. Press F7 until music volume, then F6: music stays off.
7. Close and reopen Mudlet. Walk to another area: still no music.
8. Type `mud music`: NVDA says music is off and stays off. Press
   Ctrl+Shift+M: the music for where you are starts.
9. Type `mud music stay off`, and `mud help sounds` lists the new commands.

## v0.20: Find lines with no sound (confirmed with NVDA, 2026-12-08)
- New setting, off at first: `mud quiet on` saves every game line no sound
  played for to `quiet_lines.txt` in the profile folder, once each. Blank
  lines and lines the soundpack hides are skipped. Send the lines you want
  sounds for, and they go into `EXTRA_TRIGGERS`, as the stairs did.
- `mud quiet off` stops; `mud quiet` says whether it's on and how many
  lines are saved; `mud quiet open` opens the file in a text editor;
  `mud quiet clear` empties it.

### NVDA checklist
1. Run `py converter/build.py --with-sounds`. Remove InfernoMOO and
   install `build\InfernoMOO-with-sounds.mpackage`. NVDA reads "InfernoMOO
   soundpack 0.20 loaded".
2. Type `mud quiet`. NVDA says it's off, with 0 lines saved.
3. Type `mud quiet on`. Walk around a few rooms, go up and down stairs,
   look at things.
4. Type `mud quiet`. NVDA says some lines are saved.
5. Type `mud quiet open`. A text editor opens with the lines. Room
   descriptions and the like are there; "You head down the stairs." isn't
   (it has a sound now).
6. Type `mud quiet off`, walk a bit, and `mud quiet`: the count stays the
   same.
7. Type `mud quiet clear`, then `mud quiet`: 0 lines saved.

## v0.19: Speech while you're in another window (confirmed with NVDA, 2026-12-08)
- New setting, off at first: `mud background channels` reads channel
  messages, pages and mail through NVDA while Mudlet isn't the window in
  front; `mud background all` reads all game text; `mud background off`
  goes back to reading only while Mudlet is in front. `mud background`
  says which.
- It never reads while Mudlet is in front, so nothing is read twice. Lines
  the soundpack hides aren't read. Channel messages say their channel.
- How: Mudlet can't tell when it isn't in front, so a small helper that
  comes with the package (`helper\speak.ps1`) runs beside it with no
  window. It speaks through NVDA with NVDA's 32-bit controller file (the
  one from the MUSHclient Samsara folder, so nothing was downloaded), or a
  Windows voice if NVDA isn't running. It ends when Mudlet closes.

### NVDA checklist
1. Run `py converter/build.py --with-sounds`. Remove InfernoMOO and
   install `build\InfernoMOO-with-sounds.mpackage`. NVDA reads "InfernoMOO
   soundpack 0.19 loaded".
2. Type `mud background`. NVDA says background speech is off.
3. Type `mud background channels`. NVDA says it reads channels, pages and
   mail while Mudlet isn't in front.
4. Alt+Tab to another window (this one, for example). When someone talks
   on a channel, or you page yourself, NVDA reads it, with the channel.
5. Come back to Mudlet. The next channel message is read once, not twice.
6. Type `mud background all`, go to another window: room text and other
   game lines are read too.
7. Type `mud background off`, go to another window: silence again.
8. Close Mudlet and open it again with `mud background channels` set:
   it still works (the helper starts by itself).

## v0.18: Sounds play in Mudlet on Windows (confirmed with NVDA, 2026-12-08)
- No soundpack sound had ever played in Mudlet: Mudlet on Windows uses
  Windows' own player, which plays .wav and .mp3 but not .ogg, and all the
  sounds are .ogg.
- The package with sounds inside now has them as .mp3 (made from the .ogg
  when building, with the Python add-on soundfile). It's about 176 MB.
- The soundpack still asks for the .ogg names and plays the .mp3 copy, so
  nothing else changed. Stand-ins and `mud sounds missing` use the .mp3
  too.
- If you set a sound folder that only has .ogg sounds, the soundpack says
  Mudlet on Windows can't play them and suggests `mud sounds package`.
- Volume 0 is now silent. Mudlet still played a sound at volume 0, so
  music turned all the way down kept playing. Turning it up again
  starts the music again. Turning music or ambience down also really
  stops the old loop now (Mudlet ignored the name it was stopped by).
- New: any line where you go up or down stairs ("You head down the
  stairs.", "You climb up the staircase." and so on) plays the stairs
  sound if the soundpack has no sound of its own for it. The MUSHclient
  soundpack had nothing for going down. It runs after all the other
  triggers, so lines with their own sound (like the spooky train station
  stairs) keep it. Extra lines like this live in `EXTRA_TRIGGERS` in
  `converter/build.py`, so the original file is kept as it was.
- Still silent unless stand-ins are on: "You head up through ... into
  ..." (a hall's stairs), whose sound was never in the soundpack.
  `mud sounds standins on` plays the stairs sound for it.

### NVDA checklist
1. In Mudlet's Package Manager (Alt+O), remove InfernoMOO, then install
   `build\InfernoMOO-with-sounds.mpackage`. Wait for NVDA to read
   "InfernoMOO soundpack 0.18 loaded".
2. Type `mud sounds package` (if `mud sounds` names a folder).
3. Type `mud test`. You hear the beep.
4. Walk around and watch a channel. Steps, doors and channel sounds play,
   and area music and ambience start.
5. Press F6 and F5. The sounds get louder and quieter.
6. Press F7 until NVDA says music, then F5 until it says muted (or type
   `mud volume m 0`). The music stops. Press F6: the music comes back.
7. Go down some stairs ("You head down the stairs."), and up again. You
   hear the stairs sound both ways, once each time.

## v0.17: Input line and screen options (confirmed with NVDA, 2026-12-07)
Three of Mudlet's own settings, hard to reach with NVDA, now have `mud`
commands. They change Mudlet's setting, so it's kept in the profile, and
nothing changes until you use them. NVDA says the new state each time.
- `mud clear on`, `mud clear off`, `mud clear`: empty the input line after
  each command, or keep your command there, selected (Mudlet's way).
- `mud echo on`, `mud echo off`, `mud echo`: show your sent commands in
  the output, or not.
- `mud blanks hide`, `mud blanks show`, `mud blanks`: hide the game's
  blank lines, or show them.
- `mud help settings` lists them.

### NVDA checklist
1. Run `py converter/build.py --with-sounds`. In Mudlet Samsara's Package
   Manager (Alt+O), remove InfernoMOO and install
   `build\InfernoMOO-with-sounds.mpackage`. NVDA reads "InfernoMOO
   soundpack 0.17 loaded".
2. Type `mud clear`. NVDA says the input line keeps your command.
3. Type `mud clear on`, then send `look`. The input line is empty
   afterwards (read it with NVDA's say-all or arrows).
4. Type `mud clear off`, then send `look`. `look` stays, selected.
5. Type `mud echo off`, send `look`, and press Ctrl+2: the line before the
   room isn't your command. `mud echo on` brings it back.
6. Type `mud blanks hide`. Blank lines from the game stop appearing (check
   with Ctrl+Shift+U in the output). `mud blanks show` brings them back.
7. Set the ones you like, close Mudlet and open it again. `mud clear`,
   `mud echo` and `mud blanks` say what you left them at.

## v0.16: Sounds inside the package (confirmed with NVDA, 2026-12-07)
- A second, bigger package: `build\InfernoMOO-with-sounds.mpackage`, with
  all 568 sounds inside (about 155 MB). Make it with
  `py converter/build.py --with-sounds` (add `--sounds FOLDER` to take the
  sounds from somewhere else). The small package is made as before.
- Mudlet unpacks the sounds into the profile's `InfernoMOO\sounds` folder.
  With no sound folder set, the soundpack uses them by itself. A folder
  you set with `mud sounds FOLDER` still comes first.
- `mud sounds` says whether it's using your folder or the package's
  sounds. New: `mud sounds package` forgets your folder and uses the
  package's sounds.

### NVDA checklist
1. Run `py converter/build.py --with-sounds` (or use the one already
   built).
2. Open Mudlet Samsara. In the Package Manager (Alt+O), remove InfernoMOO
   and install
   `build\InfernoMOO-with-sounds.mpackage`.
   Note roughly how long it takes. NVDA reads "InfernoMOO soundpack 0.16
   loaded".
3. Type `mud sounds`. NVDA still names your sound folder (yours comes
   first).
4. Type `mud sounds package`. NVDA says "Using the sounds that came with
   the package." Type `mud test`: you hear the beep. Walk around: sounds
   play as before.
5. Type `mud sounds`. NVDA says it's using the package's sounds.
6. To go back to your folder, type
   `mud sounds C:\path\to\Inferno`
   (or keep the package's sounds; either works).

## v0.15: Missing sounds (confirmed with NVDA, 2026-12-07)
- I searched for the missing sounds. The original soundpack on GitHub
  (olsonale/infernoMoo-soundpack, its 5 forks and 1 pull request) has the
  same 569 files and lacks the same sounds, so there was nothing to get.
- The exact count is 29 (four names on the old list, like `howl.ogg`, are
  built from the NPC's type when played, and do exist).
- `mud sounds missing` lists them, and says which have stand-ins.
- New setting, off at first: `mud sounds standins on` plays a close match
  from the folder for 15 of them, for example `steps/stairs.ogg` for
  stairs in a hall, `inv/beltloop.ogg` for a belt, and `steps/pipe.ogg`
  for `steps.pipe.ogg` (a typo in the soundpack). The other 14 stay
  silent. `mud sounds standins off` turns it off.

### NVDA checklist
1. Open Mudlet Samsara. In the Package Manager (Alt+O), remove InfernoMOO
   and install `build\InfernoMOO.mpackage` again.
   NVDA reads "InfernoMOO soundpack 0.15 loaded".
2. If you haven't yet, type
   `mud sounds C:\path\to\Inferno`.
3. Type `mud sounds missing`. NVDA says 29 are missing, 15 with
   stand-ins, which are off. Press Ctrl+2 and up to hear the list.
4. Type `mud sounds standins on`. NVDA says stand-ins are on.
5. Do something that used a missing sound, for example climb stairs in a
   hall, use a light switch, or light a cigarette. You hear a sound where
   there was silence before.
6. Type `mud sounds standins off`. The same action is silent again.

## v0.14: Substitutions (confirmed with NVDA, 2026-12-07)
- MushReader's substitutions, as `mud subst`: `add LINE==WORDS` says WORDS
  instead of LINE, `add LINE==!skip` silences it, and `remove`, `list`,
  `clear`, `on`, `off`. Saved between sessions.
- Off at first. Mudlet can't change a line before reading it, so while
  substitutions are on the soundpack reads game text itself (Mudlet's
  "Announce incoming text" is turned off, and given back by `mud subst
  off`). Lines the soundpack hides aren't read.
- While substitutions are on, `tts` and Ctrl+Shift+F12 turn the
  soundpack's reading on and off, and the soundpack's own messages are
  read too.
- If you remove the soundpack for good, type `mud subst off` first.

### NVDA checklist
1. Open Mudlet Samsara. In the Package Manager (Alt+O), remove InfernoMOO
   and install `build\InfernoMOO.mpackage` again.
   NVDA reads "InfernoMOO soundpack 0.14 loaded".
2. Type `mud subst`. NVDA says substitutions are off, with 0 saved.
3. Type `mud subst on`. Connect and walk around: NVDA reads game text as
   before. Tell me if it reads slower, cuts lines off or reads anything
   twice.
4. Pick a line you see often, for example the start of the welcome
   screen, and type `mud subst add` then the whole line, `==`, and some
   other words. When the line comes again, NVDA says your words.
5. Add another line with `==!skip`. When it comes again, NVDA skips it.
6. Type `mud subst list`. NVDA reads both.
7. Press Ctrl+Shift+F12: "Speech disabled.", and game text goes quiet.
   Press it again: "Speech enabled."
8. Type `mud subst off`. NVDA reads the lines as they really are again.
9. Type `mud subst clear` to remove the test substitutions.

## v0.13: Samsara shortcut that survives updates (confirmed with NVDA, 2026-12-07)
- The "Mudlet Samsara" desktop shortcut now starts Mudlet's launcher
  (`Mudlet_64_\Mudlet.exe`) instead of Mudlet 4.19's own folder. The
  launcher always starts the newest Mudlet, so updates won't break it.
- New `tools\make_shortcut.ps1` makes the shortcut again, for Samsara or
  any other profile. The README's setup explains it.
- The soundpack package itself hasn't changed (still 0.12).

### NVDA checklist
1. Close Mudlet. On the desktop, press Enter on **Mudlet Samsara**. Mudlet
   opens the Samsara profile straight away, as before.
2. If Mudlet shows the profile window instead, or an empty window, tell
   me: then the launcher doesn't pass the profile on, and I'll make the
   shortcut find the newest Mudlet itself.
3. Later, after a Mudlet update, try the shortcut again.

## v0.12: Stop speech when you press Enter (confirmed with NVDA, 2026-12-07)
- New setting, off at first, from MUSHclient's output_functions
  ("interrupt on enter"): when on, NVDA stops reading old text each time
  you send a command.
- Ctrl+Alt+Enter turns it on or off, as in MUSHclient. `mud interrupt on`,
  `mud interrupt off` and `mud interrupt` (says which) do the same.
- How it works: on each command sent, the soundpack sends NVDA a blank
  "most recent" announcement, which makes NVDA drop what it was saying.
  This is the part most likely to need changing after your test.

### NVDA checklist
1. Open Mudlet Samsara. In the Package Manager (Alt+O), remove InfernoMOO
   and install `build\InfernoMOO.mpackage` again.
   NVDA reads "InfernoMOO soundpack 0.12 loaded".
2. Type `mud interrupt`. NVDA says "Speech carries on when you press
   Enter."
3. Connect. Type `look` in a room with a long description, and while NVDA
   is still reading, type `inventory` and press Enter. NVDA carries on
   reading the room (the old way).
4. Press Ctrl+Alt+Enter. NVDA says "Interrupt on enter on."
5. Do step 3 again. This time NVDA stops reading the room as soon as you
   press Enter, then reads your inventory.
6. Tell me if NVDA says anything odd when it stops, like "blank" or
   "space".
7. Type `mud interrupt off`. NVDA says "Interrupt on enter off."
8. Close Mudlet and open Mudlet Samsara again. Type `mud interrupt`: the
   setting was kept.

## v0.11: Logging (confirmed with NVDA, 2026-12-07)
- Ctrl+Shift+L or `mud log` turns Mudlet's logging on or off, and says
  which. `mud log on` and `mud log off` set it. Logs are plain text files
  in the profile's `log` folder, named by date and time.
- New setting, off at first: `mud log auto on` starts logging whenever
  Mudlet opens the profile. `mud log auto off` turns that off again.
- `mud help log` reads just this part.

### NVDA checklist
1. Open Mudlet Samsara. In the Package Manager (Alt+O), remove InfernoMOO
   and install `build\InfernoMOO.mpackage` again.
   NVDA reads "InfernoMOO soundpack 0.11 loaded".
2. Press Ctrl+Shift+L. NVDA says "Logging on." Connect and type `look`.
3. Press Ctrl+Shift+L again. NVDA says "Logging off."
4. Open `%USERPROFILE%\.config\mudlet\profiles\Samsara\log`. There's a
   new text file with the room description in it.
5. Type `mud log on`, then `mud log on` again. NVDA says "Logging is
   already on." Type `mud log off`.
6. Type `mud log auto on`. Close Mudlet and open Mudlet Samsara again.
   Type `mud log`: NVDA says "Logging off.", because it was already on.
   Type `mud log auto off` to go back to the first setting.
7. If Ctrl+Shift+L does something else in Mudlet or NVDA, tell me.

## v0.10: Review cursor (confirmed with NVDA, 2026-12-07)
- Move through the output line by line without leaving the input line,
  as in MUSHclient's output_functions plugin: Ctrl+Shift+U previous,
  Ctrl+Shift+I current, Ctrl+Shift+O next, Ctrl+Shift+Y top, Ctrl+Shift+N
  bottom, Ctrl+Shift+H which line. Blank lines are skipped.
- Ctrl+Shift+Space starts a selection, and copies when pressed again.
  Ctrl+Shift+Alt+Space copies without line breaks.
- Ctrl+Shift+Alt+S opens all the output in a text editor.
- Every key has a typed command: `mud review ...`. `mud help
  review` reads just this part.
- Different from MUSHclient: the cursor starts at the newest line, not
  the oldest, and the ends say "Top:" or "Bottom:" instead of the bonk
  sound.
- Not moved: the output notepad window, clearing the output, and
  "interrupt on enter".
- Commands now start with `mud` instead of `inferno` (`mud help`,
  `mud volume up`, `mud history prev` and so on). The older `inferno`
  commands still work, so nothing you're used to breaks.

### NVDA checklist
1. Open Mudlet Samsara. In the Package Manager (Alt+O), remove InfernoMOO
   and install `build\InfernoMOO.mpackage` again.
   NVDA reads "InfernoMOO soundpack 0.10 loaded".
2. Connect and type `look`.
3. Press Ctrl+Shift+U a few times. NVDA reads older lines, one at a time.
   Ctrl+Shift+O goes back down; Ctrl+Shift+I repeats.
4. Press Ctrl+Shift+N. NVDA says "Bottom:" and the newest line. Press
   Ctrl+Shift+Y for "Top:".
5. Press Ctrl+Shift+H. NVDA says "Line N of M".
6. Press Ctrl+Shift+N, then Ctrl+Shift+Space ("Selection start."), then
   Ctrl+Shift+U twice, then Ctrl+Shift+Space ("Selection copied."). Paste
   in another program: three lines.
7. Press Ctrl+Shift+Alt+S. The output opens in a text editor.
8. Type `mud review prev` and `mud review where`. They do the same
   as the keys.
9. If any of these keys does something else in Mudlet or NVDA, tell me
   which.
10. Type `mud help speech`, then `inferno help speech`. Both read the
    speech help. Type `mud lines 2`: NVDA reads the 2nd newest line, not
    your command.

## v0.9: Recent lines (confirmed with NVDA, 2026-12-07)
- Ctrl+1 to Ctrl+0 read the 1st to 10th newest line of output, as in
  MUSHclient's output_functions plugin. Press twice quickly to copy, three
  times to paste into the input line.
- Blank lines are skipped. With no such line, NVDA says "No line."
  (MUSHclient's bonk sound isn't in the sound folder.)
- Typed command: `inferno lines N` (1 to 10). It leaves out its own
  echoed command, so `inferno lines 1` reads the line before it.
- `inferno help lines` reads just this part.

### NVDA checklist
1. Open Mudlet Samsara. In the Package Manager (Alt+O), remove InfernoMOO
   and install `build\InfernoMOO.mpackage` again.
   NVDA reads "InfernoMOO soundpack 0.9 loaded".
2. Connect and type `look`.
3. Press Ctrl+1. NVDA reads the newest line. Press Ctrl+2 and Ctrl+3 for
   older ones.
4. Press Ctrl+1 twice quickly, then paste in another program: it was
   copied. Press Ctrl+1 three times quickly: it's typed into the input
   line.
5. Type `inferno lines 2`. NVDA reads the 2nd newest line, not the
   command you typed.
6. Type `inferno lines 11`. NVDA says how to use the command.
7. If any Ctrl+number does something else in Mudlet, tell me which.

## v0.8: Help and tidy-up (confirmed with NVDA, 2026-12-07)
- `inferno help` is sorted into parts: sounds and volume, history, speech,
  keys, aliases and settings. `inferno help TOPIC` reads one part only,
  so there's less to listen through. `inferno help` on its own still
  lists everything.
- New Settings part: what is kept between sessions and how to change it.
- The Keys part now also names the channel history keys and Mudlet's own
  keys (Ctrl+Tab, Alt+O, Alt+P).
- README rewritten to set up from a fresh start: build, make a profile,
  install, sound folder, reading the output.
- The original MUSHclient files moved into a `mushclient` folder, to keep
  the project folder tidy. The package is built from there.

### NVDA checklist
1. Open Mudlet Samsara. In the Package Manager (Alt+O), remove InfernoMOO
   and install `build\InfernoMOO.mpackage` again.
   NVDA reads "InfernoMOO soundpack 0.8 loaded".
2. Type `inferno help`. The first line names the topics; the rest is the
   full list in parts.
3. Type `inferno help speech`. Only the speech commands are read.
4. Try `inferno help keys`, `inferno help history` and
   `inferno help settings`. Each reads its own part.
5. Type `inferno help nothing`. NVDA says there's no help on it and names
   the topics.
6. Open README.md and read the "Set up from a fresh start" part. Tell me
   anything that's unclear or wrong.

## v0.7: Speech on and off (confirmed with NVDA, 2026-12-07)
- Ctrl+Shift+F12 or typing `tts` turns reading of game text on or off, as
  MUSHclient's MushReader did. It uses Mudlet's own "Announce incoming text
  in screen reader" setting, so nothing changes until you press it.
- New command `inferno speech` says whether game text is read;
  `inferno speech on`, `off` and `toggle` set it. The same works as
  `tts status`, `tts on`, `tts off` and `tts`.
- "Speech enabled." and "Speech disabled." are always spoken, even when
  game text has just been turned off. Channel history keys still speak.
- Not moved from MushReader: substitutions (`subst`), `tts_stop` and
  `ftts`. Ask if you used them.

### NVDA checklist
1. Open Mudlet Samsara. In the Package Manager (Alt+O), remove InfernoMOO
   and install `build\InfernoMOO.mpackage` again.
   NVDA reads "InfernoMOO soundpack 0.7 loaded".
2. Type `inferno speech`. NVDA says "Speech is on."
3. Press Ctrl+Shift+F12. NVDA says "Speech disabled." Type `look`: NVDA
   stays quiet about the room.
4. Press Alt+1. Channel history is still spoken.
5. Type `tts`. NVDA says "Speech enabled." Type `look`: the room is read.
6. Type `inferno speech off`, then `inferno speech on`. Each is spoken.
   Then try `tts off`, `tts on` and `tts status`: the same.
7. Close Mudlet and open Mudlet Samsara again. Speech is still as you
   left it.

## v0.6: Channel history (confirmed with NVDA, 2026-12-07)
- MUSHclient's channel history plugin, ported to `mudlet/history.lua`.
  The soundpack's 57 history_add calls now fill it: each channel, pages,
  mail and an "all" list, up to 1000 messages each.
- The same keys as MUSHclient: Alt+arrows, Alt+Page Up / Page Down,
  Alt+Home / End, Alt+Space, Alt+1 to Alt+0 (twice to copy, three times to
  paste), Alt+Shift+Space copy, Alt+Shift+Enter open in a text editor,
  Alt+Shift+arrows move a channel, Alt+Shift+Delete delete, Alt+Shift+T
  timestamps.
- Every key has a typed command: `inferno history ...` (see `inferno help`
  or the README). Typing `timestamp` still works too.
- Messages are spoken with Mudlet's screen reader announcement, which
  interrupts like MUSHclient's tts_interrupt did.
- History is kept until you close Mudlet, as before.

### NVDA checklist
1. In the Package Manager, remove InfernoMOO and install
   `build\InfernoMOO.mpackage` again. NVDA reads "InfernoMOO soundpack 0.6
   loaded".
2. Before any messages arrive, press Alt+Down. NVDA says "No categories".
3. Connect, log in and wait for a few channel messages (or page yourself).
4. Press Alt+1. NVDA says "Switching to all." and the newest message,
   with how long ago it came.
5. Press Alt+Right and Alt+Left. NVDA says each channel's name and
   "N of M".
6. Press Alt+Up and Alt+Down to move through messages; keep going to hear
   "Top:" and "Bottom:".
7. Press Alt+1 twice quickly, then paste in another program: the message
   was copied. Press Alt+1 three times quickly: it's typed into Mudlet's
   input line.
8. Press Alt+Shift+T. NVDA says timestamps are off; Alt+Up now reads
   without the time. Type `timestamp` to turn them back on.
9. Press Alt+Shift+Enter. The channel opens in a text editor.
10. Type `inferno history prev` and `inferno history nextchannel`. They do
    the same as the keys.
11. If any Alt key does something else in Mudlet (like opening a menu),
    tell me which.

## v0.5: Aliases and numpad (confirmed with NVDA, 2026-12-06)
- The soundpack's 14 aliases: `autotrack`, `ss`, `craft`, `sew`, `jew`,
  `guns`, `elec`, `cook`, `chem`, `aero`, `sel`, `fish`, `area`, `pr`.
- Numpad keys from the MUSHclient world (movement, look, WHO, inventory,
  score, hide). Num Lock on only, so NVDA's review keys are untouched.
- `inferno help` and the README list the aliases and numpad keys.
- Not moved: MUSHclient's named macros (north, say, quit and so on) had no
  keys, so there was nothing to bring over. The server and port are set in
  your Mudlet profile.

### NVDA checklist
1. In the Package Manager, remove InfernoMOO and install
   `build\InfernoMOO.mpackage` again. NVDA reads "InfernoMOO soundpack 0.5
   loaded".
2. Type `inferno help`. NVDA reads the numpad keys and the aliases.
3. Connect and log in. With Num Lock on, press numpad 8, 2, 4 or 6 to
   walk, numpad 0 to look, numpad 5 for WHO.
4. Turn Num Lock off. NVDA's review keys on the numpad work as normal.
5. Type `autotrack` twice. You hear autotracking on, then off.
6. In an area with music, type `ss`. Music and ambience stop.
7. Type `pr Gv`. NVDA reads your general volume.
8. Try one prep alias you use, like `cook THING`. The game gets
   `prep THING on cook`.

## v0.4: Volume keys (confirmed with NVDA, 2026-12-06)
- F5 turns the chosen volume down, F6 turns it up, F7 chooses general,
  music or ambience, as in MUSHclient. Each step is 5, and you hear a beep
  at the new level.
- Typed commands for the same: `inferno volume down`, `inferno volume up`,
  `inferno volume next`.
- Shift+Enter sends `power` and Ctrl+Shift+Enter sends `feint` to the game.
- `inferno help` now lists the keys too.

### NVDA checklist
1. In the Package Manager, remove InfernoMOO and install
   `build\InfernoMOO.mpackage` again. NVDA reads "InfernoMOO soundpack 0.4
   loaded".
2. Type `inferno help`. NVDA reads the commands and a Keys section.
3. Press F7 a few times. NVDA reads "music volume at ...", "ambience
   volume at ...", "general volume at ..." in turn.
4. With general chosen, press F6 and F5. You hear the beep louder, then
   quieter.
5. Press F7 to choose music, connect and walk into an area, then press F5
   a few times. The music gets quieter.
6. Type `inferno volume up`, `inferno volume down`, `inferno volume next`.
   They do the same as F6, F5, F7.
7. Connect, then press Shift+Enter and Ctrl+Shift+Enter. The game answers
   to power and feint (even if only to say you can't right now).
8. Close Mudlet, open the profile again, type `inferno volume`. Your
   volumes were kept.

## v0.3: Music and ambience (confirmed with NVDA, 2026-12-06)
- Changing area stops only the old music and ambience. Footsteps and other
  short sounds now finish instead of being cut off.
- Music and ambience volume can change while they play. Mudlet can't
  change a playing sound's volume, so the loop restarts at the new volume
  and fades in.
- New command `inferno volume` says the three volumes, and
  `inferno volume KIND N` sets one (general, music or ambience, or just
  g, m, a; N from 0 to 100). Volumes are remembered.
- The saved ambience volume is now loaded properly (MUSHclient ignored case
  in its saved settings, and the soundpack relied on that).

### NVDA checklist
1. In the Package Manager, remove InfernoMOO and install
   `build\InfernoMOO.mpackage` again. NVDA reads "InfernoMOO soundpack 0.3
   loaded".
2. Connect and log in. Type `inferno volume`. NVDA reads the three volumes.
3. Walk into a new area. The old music and ambience stop, the new ones
   start, and your footstep sound isn't cut off.
4. Type `inferno volume music 10`. The music restarts quieter and NVDA
   reads the new volumes. Try `inferno volume a 60` for ambience.
5. Type `inferno volume m 200`. It's capped at 100.
6. Type `inferno volume loud`. NVDA reads how to use the command.
7. Close Mudlet, open the profile again and type `inferno volume`. Your
   volumes were kept.

## v0.2: Triggers with sounds (confirmed with NVDA, 2026-12-06)
- All 560 soundpack triggers are converted into Mudlet triggers by
  `converter/convert.py`, in MUSHclient's order.
- Like MUSHclient, only the first matching trigger runs on a line, unless
  it is set to keep evaluating.
- The soundpack's own script (volumes, autotrack and so on) is included.
- Area music and ambience start when you enter an area and stop when you
  leave it.
- Two sound paths that never worked in MUSHclient (NPC attack sounds) are
  mended. One trigger that sent sound code to the speedwalker now plays its
  sounds.
- Not yet: channel history (v0.6), volume keys (v0.4), fades (v0.3).

### NVDA checklist
1. In Mudlet, open the InfernoMOO profile (Offline). In the Package Manager
   (Toolbox menu), remove InfernoMOO, then install
   `build\InfernoMOO.mpackage` again. NVDA reads "InfernoMOO soundpack 0.2
   loaded".
2. Close Mudlet, open the profile again and press Connect.
3. Log in. Walk between a few areas: you hear footsteps, and music and
   ambience change with the area without piling up.
4. Use a channel or get a page: you hear the channel sound and NVDA reads
   the message.
5. Get into a fight: you hear swings, hits and damage sounds.
6. Watch for red error text, or anything NVDA reads with "error" in it.
   Tell me the first one if there is any.

## v0.1: Sound helper and sound folder (confirmed with NVDA, 2026-12-06)
- Mudlet package `build/InfernoMOO.mpackage`, built by `converter/build.py`.
- Sound player that stands in for MUSHclient's `ppi.play` and `ppi.stop`.
  Missing sound files are skipped quietly.
- Commands: `inferno help`, `inferno sounds`, `inferno sounds FOLDER`,
  `inferno test`. The sound folder is remembered between sessions.

### NVDA checklist
1. Build the package: `py converter/build.py`.
2. In Mudlet, open a profile (Offline is fine), open the Package Manager (Toolbox menu, then Package Manager) and install `build\InfernoMOO.mpackage`. You should hear NVDA
   read "InfernoMOO soundpack 0.1 loaded" and a line asking you to set the
   sound folder.
3. Type `inferno help`. NVDA reads the four commands.
4. Type `inferno test` before setting the folder. It says no folder is set.
5. Type `inferno sounds C:\nowhere`. It says the folder wasn't found.
6. Type `inferno sounds C:\path\to\Inferno`.
   It confirms the folder.
7. Type `inferno test`. You hear a beep.
8. Close Mudlet, open the profile again, type `inferno sounds`. It still
   shows the folder.
