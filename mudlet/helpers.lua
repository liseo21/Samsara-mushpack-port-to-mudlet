-- InfernoMOO soundpack for Mudlet: sound helper and settings.
-- Gives Mudlet the sound functions the MUSHclient soundpack used
-- (ppi.play, ppi.stop, ppi.slideVol) plus a few MUSHclient basics.

inferno = inferno or {}
inferno.version = "@VERSION@"
inferno.settingsFile = getMudletHomeDir() .. "/inferno_settings.lua"
inferno.settings = inferno.settings or { soundFolder = "" }

-- Volumes, named as in the MUSHclient soundpack.
Gv = Gv or 80 -- general
Mv = Mv or 30 -- music
Av = Av or 30 -- ambience

------------------------------------------------------------------
-- Messages
------------------------------------------------------------------
function inferno.say(text)
  echo("[Inferno] " .. text .. "\n")
  -- While substitutions are on, the soundpack does the reading, so its
  -- own messages are read here too.
  if inferno.reader then
    inferno.reader.sayMessage(text)
  end
end

------------------------------------------------------------------
-- Settings
------------------------------------------------------------------
function inferno.saveSettings()
  table.save(inferno.settingsFile, inferno.settings)
end

function inferno.loadSettings()
  if io.exists(inferno.settingsFile) then
    local loaded = {}
    table.load(inferno.settingsFile, loaded)
    for k, v in pairs(loaded) do
      inferno.settings[k] = v
    end
  end
  inferno.updatePath()
  -- Music or ambience you turned off stays off after a restart (unless
  -- set to come back: "mud music stay off").
  for _, kind in ipairs({ "music", "ambience" }) do
    inferno.loopsOff[kind] = inferno.stays(kind)
      and inferno.settings[kind .. "Off"] == true
  end
end

-- Tidy a folder path: forward slashes, no quotes, ends with "/".
function inferno.cleanFolder(folder)
  folder = folder:gsub('^%s*"?', ""):gsub('"?%s*$', "")
  folder = folder:gsub("\\", "/")
  if folder ~= "" and folder:sub(-1) ~= "/" then
    folder = folder .. "/"
  end
  return folder
end

function inferno.folderExists(folder)
  local trimmed = folder:gsub("/$", "")
  return lfs.attributes(trimmed, "mode") == "directory"
end

-- The package with sounds inside unpacks them here (Mudlet puts a
-- package's files in a folder named after it, in the profile).
inferno.packageSounds = getMudletHomeDir():gsub("\\", "/") .. "/InfernoMOO/sounds/"
-- Sounds kept outside the package's folder: "mud update install" moves or
-- downloads them here, since reinstalling deletes the package's folder.
inferno.keptSounds = getMudletHomeDir():gsub("\\", "/") .. "/InfernoMOO-sounds/"

function inferno.hasPackageSounds()
  return inferno.folderExists(inferno.packageSounds)
    or inferno.folderExists(inferno.keptSounds)
end

-- The soundpack builds sound names as path .. "general/beep.ogg". A sound
-- folder you set comes first; with none, the package's own sounds.
function inferno.soundBase()
  if inferno.settings.soundFolder ~= "" then
    return inferno.settings.soundFolder
  elseif inferno.folderExists(inferno.packageSounds) then
    return inferno.packageSounds
  elseif inferno.folderExists(inferno.keptSounds) then
    return inferno.keptSounds
  end
  return ""
end

-- With even volume on ("mud sounds even on", off at first), the levelled
-- copies in the folder's even/ part play instead, if it has them.
function inferno.updatePath()
  local base = inferno.soundBase()
  if base ~= "" and inferno.settings.evenVolume and inferno.folderExists(base .. "even/") then
    path = base .. "even/"
  else
    path = base
  end
end

-- "mud sounds even on" / "off": switch, and move playing music and
-- ambience over to the other copies.
function inferno.evenCommand(word)
  local base = inferno.soundBase()
  local has = base ~= "" and inferno.folderExists(base .. "even/")
  if word == "" then
    inferno.say("Even volume is " .. (inferno.settings.evenVolume and "on" or "off") .. "."
      .. (has and "" or " These sounds have no even-volume copies."))
    return
  elseif word ~= "on" and word ~= "off" then
    inferno.say("Type: mud sounds even on, or mud sounds even off")
    return
  end
  inferno.settings.evenVolume = (word == "on")
  inferno.saveSettings()
  local old = path
  inferno.updatePath()
  if old ~= path and old ~= "" then
    for loopId, loop in pairs(inferno.loops) do
      if loop.file:sub(1, #old) == old then
        local moved = path .. loop.file:sub(#old + 1)
        if io.exists(moved) then
          loop.file = moved
          stopSounds({ tag = "inferno" .. loopId })
          if not inferno.loopsOff[loop.kind] then
            inferno.startSound(loopId, loop.file, true, loop.vol)
          end
        end
      end
    end
  end
  if word == "off" then
    inferno.say("Even volume off: sounds play at their own volumes.")
  elseif has then
    inferno.say("Even volume on: all sounds play at about the same loudness.")
  else
    inferno.say("Even volume is on, but these sounds have no even-volume copies. "
      .. "Type mud update install, or install the package with sounds.")
  end
end

-- "mud sounds package": forget the set folder and use the package's sounds.
function inferno.usePackageSounds()
  if not inferno.hasPackageSounds() then
    inferno.say("This package has no sounds inside. Install InfernoMOO-with-sounds.mpackage, or type: mud sounds <folder>")
    return
  end
  inferno.settings.soundFolder = ""
  inferno.saveSettings()
  inferno.updatePath()
  inferno.say("Using the sounds that came with the package.")
end

function inferno.setSoundFolder(folder)
  folder = inferno.cleanFolder(folder)
  if not inferno.folderExists(folder) then
    inferno.say("Folder not found: " .. folder)
    return
  end
  inferno.settings.soundFolder = folder
  inferno.saveSettings()
  inferno.updatePath()
  inferno.say("Sound folder set to " .. folder)
  inferno.warnOgg(folder)
end

-- Mudlet on Windows plays .mp3 and .wav but not .ogg.
function inferno.warnOgg(folder)
  if getOS() == "windows" and not io.exists(folder .. "general/beep.mp3")
      and io.exists(folder .. "general/beep.ogg") then
    inferno.say("This folder's sounds are .ogg, which Mudlet on Windows can't play. "
      .. "The package with sounds inside has them as .mp3: type mud sounds package.")
  end
end

function inferno.showSoundFolder()
  local folder = inferno.settings.soundFolder
  if folder == "" and inferno.hasPackageSounds() then
    inferno.say("Using the sounds that came with the package.")
  elseif folder == "" then
    inferno.say("No sound folder set. Type: mud sounds <folder>")
  elseif inferno.folderExists(folder) then
    inferno.say("Sound folder: " .. folder)
    inferno.warnOgg(folder)
  else
    inferno.say("Sound folder is set to " .. folder .. " but it can't be found.")
  end
end

------------------------------------------------------------------
-- Sound player (replaces MUSHclient's LuaAudio / ppi)
------------------------------------------------------------------
ppi = ppi or {}
inferno.nextSoundId = inferno.nextSoundId or 0
-- Looping sounds still playing (area music and ambience), by id.
inferno.loops = inferno.loops or {}

function inferno.clampVolume(vol)
  return math.max(0, math.min(100, tonumber(vol) or Gv))
end

function inferno.startSound(id, file, looping, vol, fadein)
  -- Mudlet doesn't play volume 0 silently, so at 0 don't play at all. A
  -- loop is still remembered (ppi.play), so turning it up starts it again.
  if vol <= 0 then
    return
  end
  playSoundFile({
    name = file,
    volume = vol,
    loops = looping and -1 or 1,
    key = "inferno" .. id,
    -- Mudlet stops sounds by tag (it ignores key for sounds), so each
    -- sound gets its own.
    tag = "inferno" .. id,
    fadein = fadein,
  })
end

-- Play a sound file. loop: 1 to loop forever, 0 to play once.
-- pan is ignored (Mudlet can't pan). vol: 0 to 100.
-- Returns an id for ppi.stop, or 0 if the file is missing.
-- The file to play for a sound name: its .mp3 copy if there is one (Mudlet
-- on Windows can't play .ogg; the package with sounds inside has them as
-- .mp3), otherwise the file itself. nil if neither is there.
function inferno.soundFile(file)
  local mp3 = file:gsub("%.ogg$", ".mp3")
  if mp3 ~= file and io.exists(mp3) then
    return mp3
  end
  if io.exists(file) then
    return file
  end
  return nil
end

function ppi.play(file, loop, pan, vol)
  if not file then
    return 0
  end
  -- The line being handled has a sound (for "mud quiet").
  if inferno.quiet then
    inferno.quiet.soundPlayed()
  end
  file = inferno.soundFile(file) or inferno.standIn(file)
  if not file then
    return 0
  end
  inferno.nextSoundId = inferno.nextSoundId + 1
  local id = inferno.nextSoundId
  local looping = (loop == 1)
  vol = inferno.clampVolume(vol)
  -- Loops are area music and ambience. While one kind is off, its loops
  -- are remembered but not started, so turning it on can start them.
  local kind = looping and inferno.loopKind(file)
  if not (kind and inferno.loopsOff[kind]) then
    inferno.startSound(id, file, looping, vol)
  end
  if looping then
    inferno.loops[id] = { file = file, vol = vol, kind = kind }
  end
  return id
end

------------------------------------------------------------------
-- Missing sounds
-- 29 sounds the soundpack names were never in it (nor in the original on
-- GitHub); all but one (player/drink) now have stand-ins. With stand-ins on ("mud sounds standins on", off at first), a
-- close match from the folder plays instead of silence.
------------------------------------------------------------------
inferno.standins = {
  ["steps.pipe.ogg"] = "steps/pipe.ogg",            -- a typo in the soundpack
  ["items/beltloop.ogg"] = "inv/beltloop.ogg",
  ["inv/belt.ogg"] = "inv/beltloop.ogg",
  ["steps/hall/stairs.ogg"] = "steps/stairs.ogg",
  ["steps/sludge.ogg"] = "player/sludge.ogg",
  ["steps/struggle water.ogg"] = "steps/struggle.ogg",
  ["inv/cig_smoke.ogg"] = "inv/smoke.ogg",
  ["inv/cig_light.ogg"] = "inv/light_on.ogg",
  ["inv/cig_out.ogg"] = "inv/light_off.ogg",
  ["inv/switch.ogg"] = "extra/switch.ogg",
  ["inv/put.ogg"] = "inv/stow.ogg",
  ["computer/button.ogg"] = "extra/computer_button.ogg",
  ["combat/swings/chlunge.ogg"] = "combat/swings/lunge.ogg",
  ["combat/swings/snap.ogg"] = "combat/snap.ogg",
  ["craft/dig/debris.ogg"] = "craft/dig/1.ogg",
  -- v0.23: free (CC0) sounds found for the rest, trimmed and levelled, in
  -- extra/ (see extra/SOURCES.txt; v0.25 swapped some for Kenney's); and
  -- two more from the soundpack.
  ["npcs/her/gruntsspecial 2.ogg"] = "npcs/her/grunts/special2.ogg", -- a typo
  ["npcs/attacks/3.ogg"] = "damage/stab.ogg",
  ["npcs/attacks/1.ogg"] = "extra/weapon_ready.ogg",
  ["com/ooc.ogg"] = "extra/ooc.ogg",
  ["combat/spray1.ogg"] = "extra/shrapnel.ogg",
  ["combat/swings/4.ogg"] = "extra/swing.ogg",
  ["combat/swings/flail.ogg"] = "extra/flail.ogg",
  ["combat/swings/whoosh.ogg"] = "extra/whoosh.ogg",
  ["obj/camflash.ogg"] = "extra/alarm.ogg",
  ["physics/robo fall.ogg"] = "extra/robot_fall.ogg",
  ["player/charcheck.ogg"] = "extra/connected.ogg",
  ["player/transfer.ogg"] = "extra/payment.ogg",
  ["skills/acid.ogg"] = "extra/acid.ogg",
}

-- Stand-ins for sound names the soundpack builds while playing (from the
-- monster's pronoun), so they aren't in the sound list.
inferno.builtStandins = {
  ["npcs/her/cackle.ogg"] = "npcs/her/laugh.ogg",
  ["npcs/him/cackle.ogg"] = "npcs/him/laugh.ogg",
  ["npcs/his/cackle.ogg"] = "npcs/his/laugh.ogg",
  ["npcs/it/cackle.ogg"] = "extra/cackle.ogg",
  ["npcs/its/cackle.ogg"] = "extra/cackle.ogg",
  ["npcs/it/power.ogg"] = "extra/creature_power.ogg",
  ["npcs/its/power.ogg"] = "extra/creature_power.ogg",
}

-- The sound to play instead of a missing one, or nil.
function inferno.standIn(file)
  if not inferno.settings.standins or not path or path == "" then
    return nil
  end
  if file:sub(1, #path) ~= path then
    return nil
  end
  local name = file:sub(#path + 1)
  local instead = inferno.standins[name] or inferno.builtStandins[name]
  if instead then
    return inferno.soundFile(path .. instead)
  end
  return nil
end

-- The soundpack's sounds that aren't in the sound folder.
function inferno.missingSounds()
  local missing = {}
  for _, name in ipairs(inferno.soundNames or {}) do
    if not inferno.soundFile(path .. name) then
      missing[#missing + 1] = name
    end
  end
  return missing
end

function inferno.missingCommand()
  if path == "" then
    inferno.say("No sound folder set. Type: mud sounds <folder>")
    return
  end
  local missing = inferno.missingSounds()
  if #missing == 0 then
    inferno.say("No sounds are missing.")
    return
  end
  local lines, covered = {}, 0
  for _, name in ipairs(missing) do
    local instead = inferno.standins[name]
    if instead then
      covered = covered + 1
      lines[#lines + 1] = name .. " (stand-in: " .. instead .. ")"
    else
      lines[#lines + 1] = name
    end
  end
  echo(table.concat(lines, "\n") .. "\n")
  inferno.say(#missing .. " sounds are missing; " .. covered .. " have stand-ins, which are "
    .. (inferno.settings.standins and "on" or "off") .. ". Use Ctrl+1 and up to read the list.")
end

function inferno.standinsCommand(word)
  if word == "" then
    inferno.say("Stand-ins for missing sounds are " .. (inferno.settings.standins and "on" or "off") .. ".")
    return
  elseif word == "on" or word == "off" then
    inferno.settings.standins = (word == "on")
    inferno.saveSettings()
    inferno.say(word == "on" and "Stand-ins on: close matches play for missing sounds."
      or "Stand-ins off: missing sounds stay silent.")
  else
    inferno.say("Type: mud sounds standins on, or mud sounds standins off")
  end
end

-- Stop one sound by id. ppi.stop(0) stops all looping sounds; the area
-- triggers use it to end the old area's music and ambience. One-off
-- sounds, like footsteps, are left to finish.
function ppi.stop(id)
  if id == 0 then
    for loopId in pairs(inferno.loops) do
      stopSounds({ tag = "inferno" .. loopId })
    end
    inferno.loops = {}
    -- A new area: music and ambience you turned off stay off, unless set
    -- to come back ("mud music stay off", "mud ambience stay off").
    for kind in pairs(inferno.loopsOff) do
      if not inferno.stays(kind) then
        inferno.loopsOff[kind] = false
      end
    end
  elseif id and id > 0 then
    stopSounds({ tag = "inferno" .. id })
    inferno.loops[id] = nil
  end
end

-- Change a looping sound's volume. Mudlet can't change the volume of a
-- sound while it plays, so the loop starts again at the new volume,
-- fading in over the given time (milliseconds).
function ppi.slideVol(vol, id, time)
  local loop = inferno.loops[id]
  if not loop then
    return
  end
  loop.vol = inferno.clampVolume(vol)
  stopSounds({ tag = "inferno" .. id })
  if inferno.loopsOff[loop.kind] then
    return
  end
  inferno.startSound(id, loop.file, true, loop.vol, tonumber(time))
end

------------------------------------------------------------------
-- Music and ambience on or off, each on its own
-- ("mud music", Ctrl+Shift+M; "mud ambience", Ctrl+Shift+A; "ss" both).
-- Turning one off keeps its loops remembered, so it can start again.
-- Once off, music stays off in new areas and after Mudlet restarts, until
-- you turn it on; ambience the same. "mud music stay off" goes back to the
-- MUSHclient way, where it comes back in the next area.
------------------------------------------------------------------
inferno.loopsOff = inferno.loopsOff or { music = false, ambience = false }
inferno.loopKeys = { music = "Ctrl+Shift+M", ambience = "Ctrl+Shift+A" }

-- Whether this kind stays off once turned off: yes, unless set to come back.
function inferno.stays(kind)
  return inferno.settings[kind .. "Stays"] ~= false
end

-- Ambience files are in music/am/; other loops are music.
function inferno.loopKind(file)
  if file:find("music/am/", 1, true) then
    return "ambience"
  end
  return "music"
end

local function capital(word)
  return word:sub(1, 1):upper() .. word:sub(2)
end

-- Turn one kind off, without speaking. Returns what to say.
function inferno.loopOff(kind)
  for loopId, loop in pairs(inferno.loops) do
    if loop.kind == kind then
      stopSounds({ tag = "inferno" .. loopId })
    end
  end
  inferno.loopsOff[kind] = true
  inferno.settings[kind .. "Off"] = true
  inferno.saveSettings()
  if inferno.stays(kind) then
    return capital(kind) .. " off until you turn it on (mud " .. kind .. " on, or "
      .. inferno.loopKeys[kind] .. ")."
  end
  return capital(kind) .. " stopped until the next area."
end

function inferno.loopOn(kind)
  inferno.loopsOff[kind] = false
  inferno.settings[kind .. "Off"] = false
  inferno.saveSettings()
  for loopId, loop in pairs(inferno.loops) do
    if loop.kind == kind then
      inferno.startSound(loopId, loop.file, true, loop.vol)
    end
  end
  return capital(kind) .. " on."
end

-- "ss": music and ambience both off.
function inferno.stopAllLoops()
  inferno.say(inferno.loopOff("music") .. " " .. inferno.loopOff("ambience"))
end

-- "mud music ..." and "mud ambience ...".
function inferno.loopCommand(kind, rest)
  local word = rest:lower()
  local stays = inferno.stays(kind) and "on" or "off"
  if word == "" then
    inferno.say(capital(kind) .. " is " .. (inferno.loopsOff[kind] and "off" or "on")
      .. ". Staying off in new areas is " .. stays .. ".")
  elseif word == "off" then
    inferno.say(inferno.loopOff(kind))
  elseif word == "on" then
    inferno.say(inferno.loopOn(kind))
  elseif word == "toggle" then
    if inferno.loopsOff[kind] then
      inferno.say(inferno.loopOn(kind))
    else
      inferno.say(inferno.loopOff(kind))
    end
  elseif word == "stay" then
    inferno.say(capital(kind) .. " staying off in new areas is " .. stays .. ".")
  elseif word == "stay on" or word == "stay off" then
    inferno.settings[kind .. "Stays"] = (word == "stay on")
    inferno.saveSettings()
    inferno.say(word == "stay on"
      and "Once you turn " .. kind .. " off, it stays off until you turn it on."
      or capital(kind) .. " comes back in the next area after you stop it.")
  else
    inferno.say("Type: mud " .. kind .. " on, off, toggle, stay on or stay off")
  end
end

------------------------------------------------------------------
-- MUSHclient basics the soundpack uses
------------------------------------------------------------------
function Note(text)
  echo(tostring(text) .. "\n")
end

-- MUSHclient variable names ignore case.
function SetVariable(name, value)
  inferno.settings.vars = inferno.settings.vars or {}
  inferno.settings.vars[name:lower()] = tostring(value)
  inferno.saveSettings()
end

function GetVariable(name)
  return inferno.settings.vars and inferno.settings.vars[name:lower()] or nil
end

function Send(text)
  send(text)
end

-- Run a command as if typed, so aliases see it. history_add goes
-- straight to the channel history (mudlet/history.lua).
function Execute(command)
  if command:lower():match("^history_add ") then
    inferno.history.addCommand(command)
    return
  end
  expandAlias(command)
end

-- Run MUSHclient script text that uses wildcards as bare code (like
-- area=%1): paste the wildcards in, then run it, as MUSHclient did.
function inferno.run(code)
  code = code:gsub("%%(%d)", function(n)
    return matches[tonumber(n) + 1] or ""
  end)
  local f, err = loadstring(code)
  if not f then
    inferno.say("Script error: " .. err)
    return
  end
  f()
end

------------------------------------------------------------------
-- Trigger order
-- MUSHclient stops at the first trigger that matches a line, unless
-- that trigger says "keep evaluating". Mudlet runs every match, so each
-- converted trigger asks inferno.claim() first.
------------------------------------------------------------------
inferno.lineClaimed = false

function inferno.newLine()
  inferno.lineClaimed = false
  if inferno.reader then
    inferno.reader.noteLine(line)
  end
  if inferno.background then
    inferno.background.noteLine(line)
  end
  if inferno.quiet then
    inferno.quiet.noteLine(line)
  end
end

-- Returns true if this trigger should run. keep: the trigger lets later
-- triggers run too.
function inferno.claim(keep)
  if inferno.lineClaimed then
    return false
  end
  if not keep then
    inferno.lineClaimed = true
  end
  return true
end

------------------------------------------------------------------
-- Commands
------------------------------------------------------------------
inferno.helpText = [[
InfernoMOO soundpack help. Commands start with mud (the older inferno works too).
For one part only, type mud help and a topic,
sounds, update, history, lines, review, speech, log, keys, aliases or settings.

Sounds and volume:
  mud help            this list
  mud help TOPIC      one part of this list (sounds, update, history, lines,
                          review, speech, log, keys, aliases, settings)
  mud sounds          say where the sound folder is
  mud sounds FOLDER   set the sound folder
  mud sounds package  use the sounds that came with the package (if it has them)
  mud sounds missing  list the soundpack's sounds that aren't in the folder
  mud sounds even on, mud sounds even off   play every sound at about the
                          same loudness, or at its own (off at first)
  mud sounds standins on, mud sounds standins off   play close matches for
                          missing sounds, or stay silent (off at first)
  mud quiet on        save game lines no sound played for, once each, to
                          quiet_lines.txt in the profile (off at first)
  mud quiet off       stop saving them
  mud quiet           say whether it's on, and how many lines are saved
  mud quiet open      open the saved lines in a text editor
  mud quiet clear     empty the saved lines
  mud music           say whether music is on or off
  mud music off       turn music off
  mud music on        turn music on again
  mud music toggle    music on or off (Ctrl+Shift+M)
  mud music stay on   once off, music stays off in new areas and after
                          Mudlet restarts, until you turn it on (the first
                          setting)
  mud music stay off  music you stop comes back in the next area
  mud ambience ...    the same for ambience: mud ambience, on, off,
                          toggle (Ctrl+Shift+A), stay on, stay off
  ss                  music and ambience both off
  mud test            play a test beep
  mud volume          say the three volumes
  mud volume KIND N   set general, music or ambience volume to N (0 to 100)
  mud volume up       turn the chosen volume up by 5 (F6)
  mud volume down     turn the chosen volume down by 5 (F5)
  mud volume next     choose general, music or ambience volume (F7)

Updates:
  mud update          check for a newer version (Ctrl+Shift+Alt+U)
  mud update install  download the newest version and reinstall it, keeping
                          your settings; sounds too, if you have none or
                          they've changed
  mud update auto on  check when Mudlet opens, and only tell you (off at first)
  mud update auto off don't check by itself
  mud update auto     say whether it checks by itself

History (channel history):
  mud history next    next (newer) message in this channel (Alt+Down)
  mud history prev    previous (older) message (Alt+Up)
  mud history next10  10 messages newer (Alt+Page Down)
  mud history prev10  10 messages older (Alt+Page Up)
  mud history last    newest message (Alt+End)
  mud history first   oldest message (Alt+Home)
  mud history repeat  say the current message again (Alt+Space)
  mud history nextchannel   next channel (Alt+Right)
  mud history prevchannel   previous channel (Alt+Left)
  mud history N       read the Nth newest message, 1 to 10 (Alt+1 to Alt+0;
                          press twice quickly to copy, three times to paste)
  mud history copy    copy the current message (Alt+Shift+Space)
  mud history open    open this channel in a text editor (Alt+Shift+Enter)
  mud history moveright     move this channel right in the list (Alt+Shift+Right)
  mud history moveleft      move this channel left (Alt+Shift+Left)
  mud history delete  delete this channel's history (Alt+Shift+Delete)
  mud history timestamps    spoken times on or off (Alt+Shift+T, or type timestamp)

Lines (recent lines of output):
  mud lines N         read the Nth newest line of output, 1 to 10 (Ctrl+1 to
                          Ctrl+0; press twice quickly to copy, three times to paste)

Review (moving through the output without leaving the input line):
  mud review prev     previous line (Ctrl+Shift+U)
  mud review current  say the current line again (Ctrl+Shift+I)
  mud review next     next line (Ctrl+Shift+O)
  mud review top      oldest line (Ctrl+Shift+Y)
  mud review bottom   newest line (Ctrl+Shift+N)
  mud review where    say which line you're on (Ctrl+Shift+H)
  mud review select   start a selection, then again to copy it (Ctrl+Shift+Space)
  mud review selectspace    the same, copied without line breaks
                          (Ctrl+Shift+Alt+Space)
  mud review snapshot open all the output in a text editor (Ctrl+Shift+Alt+S)

Speech:
  tts                    game text speech on or off (Ctrl+Shift+F12)
  tts on, tts off         turn game text speech on or off
  tts status              say whether game text is read out
  mud speech          say whether game text is read out (or tts status)
  mud speech toggle   game text speech on or off (Ctrl+Shift+F12, or tts)
  mud speech on, mud speech off   turn game text speech on or off
                          (or tts on, tts off)
  mud background channels read channels, pages and mail through NVDA while
                          Mudlet isn't the window in front
  mud background all      read all game text while Mudlet isn't in front
  mud background off      only read while Mudlet is in front (the first setting)
  mud background          say which
  mud subst               say whether substitutions are on, and how many
  mud subst on, mud subst off   the soundpack reads game text with your
                          substitutions, or Mudlet reads it (off at first)
  mud subst add LINE==WORDS     say WORDS instead of LINE; WORDS !skip silences it
  mud subst remove LINE   remove a substitution
  mud subst list          read all substitutions
  mud subst clear         remove all substitutions
  mud interrupt           say whether speech stops when you press Enter
  mud interrupt on, mud interrupt off   stop speech when you press Enter, or
                          not (off at first; Ctrl+Alt+Enter turns it on or off)

Keys:
  F5, F6, F7              volume down, up, choose which
  Ctrl+Shift+M            music on or off
  Ctrl+Shift+A            ambience on or off
  Ctrl+Shift+Alt+U        check for updates
  Shift+Enter             power (sends power to the game)
  Ctrl+Shift+Enter        feint (sends feint to the game)
  Ctrl+Shift+F12          game text speech on or off
  Ctrl+Shift+L            logging on or off
  Ctrl+Alt+Enter          stop speech when you press Enter, on or off
  Alt+arrows, Alt+Home, Alt+End, Alt+Page Up, Alt+Page Down, Alt+Space,
  Alt+1 to Alt+0, Alt+Shift keys   channel history (see mud help history)
  Ctrl+1 to Ctrl+0        read recent lines of output (see mud help lines)
  Ctrl+Shift+U I O Y N H, Ctrl+Shift+Space, Ctrl+Shift+Alt+Space,
  Ctrl+Shift+Alt+S        review the output (see mud help review)
  Numpad (Num Lock on)    8 2 4 6 north south west east, 7 9 1 3 nw ne sw se,
                          - up, + down, 0 look, 5 WHO, / inventory, * score, . hide
  Mudlet's own keys       Ctrl+Tab between input line and output (if set in
                          Preferences), Alt+O Package Manager, Alt+P Preferences

Aliases (soundpack aliases):
  autotrack               autotracking on or off
  ss                      music and ambience both off (see mud help sounds)
  craft on, craft off     show or hide crafting progress lines
  sew, jew, guns, cook, chem THING   prep THING on that skill
  elec THING, aero THING  prep THING on electron, on console
  sel THING               select THING
  fish PLACE              cast pole to PLACE
  area N                  set the area number (for testing)
  pr CODE                 print the value of Lua CODE (for testing)

Settings (all kept between sessions):
  Sound folder            mud sounds FOLDER, or mud sounds package
  Even volume             mud sounds even on, mud sounds even off (off at first)
  Stand-in sounds         mud sounds standins on, mud sounds standins off
                          (off at first)
  Save quiet lines        mud quiet on, mud quiet off (off at first)
  Music stays off         mud music stay on, mud music stay off (on at first)
  Ambience stays off      mud ambience stay on, mud ambience stay off
                          (on at first)
  Check for updates       mud update auto on, mud update auto off
                          (off at first)
  Volumes                 mud volume, or F5, F6, F7
  Spoken times in history mud history timestamps, or Alt+Shift+T
  Game text speech        tts, or Ctrl+Shift+F12 (Mudlet's own "Announce
                          incoming text in screen reader" setting)
  Start logging by itself mud log auto on, mud log auto off (off at first)
  Substitutions           mud subst on, mud subst off (off at first), and the
                          substitutions you add
  Stop speech on Enter    mud interrupt on, mud interrupt off, or Ctrl+Alt+Enter
                          (off at first)
  Background speech       mud background channels, mud background all,
                          mud background off (off at first)
  Clear the input line    mud clear on, mud clear off (Mudlet's own setting;
                          off keeps your command, selected; mud clear says which)
  Show sent commands      mud echo on, mud echo off
                          (Mudlet's own setting; mud echo says which)
  Blank lines             mud blanks hide, mud blanks show
                          (Mudlet's own setting; mud blanks says which)

Log (saving game output to a text file):
  mud log                 logging on or off (Ctrl+Shift+L)
  mud log on, mud log off turn logging on or off
  mud log auto on         start logging whenever Mudlet opens this profile
  mud log auto off        don't start logging by itself (the first setting)
  mud log auto            say whether logging starts by itself
                          Logs go in the profile's log folder, one text file
                          each time, named by date and time.]]

-- "mud help TOPIC": the part of the help whose heading starts with
-- TOPIC, or has it in brackets ("History (channel history):").
function inferno.helpTopic(topic)
  topic = topic:lower()
  local inside, lines = false, {}
  for line in (inferno.helpText .. "\n"):gmatch("(.-)\n") do
    local heading = line:match("^(%S.*):$")
    if heading then
      heading = heading:lower()
      inside = heading:sub(1, #topic) == topic
          or heading:find("(" .. topic, 1, true) ~= nil
          or heading:find(" " .. topic, 1, true) ~= nil
    elseif line == "" then
      inside = false
    end
    if inside then
      lines[#lines + 1] = line
    end
  end
  if #lines == 0 then
    return nil
  end
  return table.concat(lines, "\n")
end

function inferno.command(args)
  args = args or ""
  local cmd, rest = args:match("^%s*(%S*)%s*(.-)%s*$")
  cmd = (cmd or ""):lower()
  if cmd == "" or (cmd == "help" and rest == "") then
    echo(inferno.helpText .. "\n")
  elseif cmd == "help" then
    local part = inferno.helpTopic(rest)
    if part then
      echo(part .. "\n")
    else
      inferno.say("No help on " .. rest .. ". Topics: sounds, update, history, lines, review, speech, log, keys, aliases, settings.")
    end
  elseif cmd == "sounds" then
    local lower = rest:lower()
    if rest == "" then
      inferno.showSoundFolder()
    elseif lower == "package" then
      inferno.usePackageSounds()
    elseif lower == "missing" then
      inferno.missingCommand()
    elseif lower:match("^even") then
      inferno.evenCommand(lower:match("^even%s*(.-)%s*$"))
    elseif lower:match("^standins") then
      inferno.standinsCommand(lower:match("^standins%s*(.-)%s*$"))
    else
      inferno.setSoundFolder(rest)
    end
  elseif cmd == "test" then
    inferno.test()
  elseif cmd == "volume" then
    inferno.volumeCommand(rest)
  elseif cmd == "history" then
    inferno.history.command(rest)
  elseif cmd == "speech" then
    inferno.speechCommand(rest)
  elseif cmd == "lines" then
    inferno.lines.command(rest)
  elseif cmd == "review" then
    inferno.review.command(rest)
  elseif cmd == "log" then
    inferno.logCommand(rest)
  elseif cmd == "interrupt" then
    inferno.interruptCommand(rest)
  elseif cmd == "subst" then
    inferno.reader.command(rest)
  elseif cmd == "background" then
    inferno.background.command(rest)
  elseif cmd == "quiet" then
    inferno.quiet.command(rest)
  elseif cmd == "music" or cmd == "ambience" then
    inferno.loopCommand(cmd, rest)
  elseif cmd == "update" then
    inferno.update.command(rest)
  elseif cmd == "clear" or cmd == "echo" or cmd == "blanks" then
    inferno.optionCommand(cmd, rest)
  else
    inferno.say("Unknown command. Type: mud help")
  end
end

------------------------------------------------------------------
-- Speech of game text
-- Mudlet reads incoming text itself ("Announce incoming text in screen
-- reader"). This turns that on or off, as MushReader's tts command did.
------------------------------------------------------------------
-- While substitutions are on the soundpack does the reading, so speech on
-- and off is the soundpack's own; otherwise it's Mudlet's setting.
function inferno.speechOn()
  if inferno.reader and inferno.reader.on() then
    return inferno.reader.speaking()
  end
  if not getConfig then
    return nil
  end
  return getConfig("announceIncomingText") and true or false
end

-- Announced, not echoed, so it's heard even with speech just turned off.
function inferno.speechSay(text)
  if announce then
    announce(text)
  else
    inferno.say(text)
  end
end

function inferno.speechCommand(rest)
  local current = inferno.speechOn()
  local reading = inferno.reader and inferno.reader.on()
  if current == nil or not (setConfig or reading) then
    inferno.say("This Mudlet can't turn game text speech on or off. Use Preferences instead.")
    return
  end
  local word = (rest or ""):lower()
  local wanted
  if word == "" or word == "status" then
    inferno.speechSay("Speech is " .. (current and "on" or "off") .. ".")
    return
  elseif word == "on" then
    wanted = true
  elseif word == "off" then
    wanted = false
  elseif word == "toggle" then
    wanted = not current
  else
    inferno.say("Type: tts, or tts on, tts off, tts status")
    return
  end
  if reading then
    inferno.reader.setSpeaking(wanted)
  else
    setConfig("announceIncomingText", wanted)
  end
  inferno.speechSay(wanted and "Speech enabled." or "Speech disabled.")
end

------------------------------------------------------------------
-- Logging: Mudlet's own log of game output, to a text file in the
-- profile's log folder. "mud log auto on" starts it whenever the
-- soundpack loads (off unless you turn it on).
------------------------------------------------------------------
-- Mudlet's startLogging codes: 1 started, 0 stopped, -1 already on,
-- -2 already off.
function inferno.setLogging(on)
  if not startLogging then
    inferno.speechSay("This Mudlet can't log from a script. Use the log button instead.")
    return nil
  end
  local ok, message, code = startLogging(on)
  return code, message
end

function inferno.logCommand(rest)
  local word = (rest or ""):lower()
  if word == "auto on" or word == "auto off" then
    inferno.settings.autoLog = (word == "auto on")
    inferno.saveSettings()
    inferno.speechSay(inferno.settings.autoLog
      and "Logging will start whenever Mudlet opens this profile."
      or "Logging won't start by itself.")
    return
  elseif word == "auto" then
    inferno.speechSay(inferno.settings.autoLog
      and "Logging starts by itself." or "Logging doesn't start by itself.")
    return
  end
  local code
  if word == "" or word == "toggle" then
    code = inferno.setLogging(true)
    if code == -1 then
      code = inferno.setLogging(false)
    end
  elseif word == "on" then
    code = inferno.setLogging(true)
  elseif word == "off" then
    code = inferno.setLogging(false)
  else
    inferno.say("Type: mud log, mud log on, mud log off, mud log auto on, mud log auto off")
    return
  end
  if code == 1 then
    inferno.speechSay("Logging on.")
  elseif code == 0 then
    inferno.speechSay("Logging off.")
  elseif code == -1 then
    inferno.speechSay("Logging is already on.")
  elseif code == -2 then
    inferno.speechSay("Logging is already off.")
  end
end

------------------------------------------------------------------
-- Stop speech on Enter: MUSHclient's "interrupt on enter". Off unless
-- turned on. Sending a command makes NVDA stop the text it was reading.
------------------------------------------------------------------
-- A blank "most recent" announcement: NVDA drops what it was saying to
-- read it, and there's nothing to read.
function inferno.stopSpeech()
  if announce then
    announce(" ", "importantmostrecent")
  end
end

function inferno.onSend()
  if inferno.settings.interrupt then
    inferno.stopSpeech()
  end
end

if inferno.sendHandler then
  killAnonymousEventHandler(inferno.sendHandler)
end
inferno.sendHandler = registerAnonymousEventHandler("sysDataSendRequest", "inferno.onSend")

function inferno.interruptCommand(rest)
  local word = (rest or ""):lower()
  if word == "" then
    inferno.speechSay(inferno.settings.interrupt
      and "Speech stops when you press Enter."
      or "Speech carries on when you press Enter.")
    return
  elseif word == "on" then
    inferno.settings.interrupt = true
  elseif word == "off" then
    inferno.settings.interrupt = false
  elseif word == "toggle" then
    inferno.settings.interrupt = not inferno.settings.interrupt
  else
    inferno.say("Type: mud interrupt, mud interrupt on, mud interrupt off")
    return
  end
  inferno.saveSettings()
  inferno.speechSay(inferno.settings.interrupt
    and "Interrupt on enter on." or "Interrupt on enter off.")
end

------------------------------------------------------------------
-- Mudlet's own input line and screen settings, as mud commands
-- ("mud clear", "mud echo", "mud blanks"). Each is Mudlet's setting, kept
-- in the profile; nothing changes until the command is used.
------------------------------------------------------------------
inferno.mudletOptions = {
  clear = {
    setting = "autoClearInputLine",
    words = { on = true, off = false },
    usage = "Type: mud clear, mud clear on, mud clear off",
    say = function(v)
      return v and "Input line clears after each command."
        or "Input line keeps your command, selected."
    end,
  },
  echo = {
    setting = "showSentText",
    words = { on = true, off = false },
    usage = "Type: mud echo, mud echo on, mud echo off",
    say = function(v)
      return v and "Sent commands are shown in the output."
        or "Sent commands are not shown in the output."
    end,
  },
  blanks = {
    setting = "blankLinesBehaviour",
    words = { hide = "hide", show = "show" },
    usage = "Type: mud blanks, mud blanks hide, mud blanks show",
    say = function(v)
      if v == "hide" then return "Blank lines are hidden." end
      if v == "replacewithspace" then return "Blank lines show as a space." end
      return "Blank lines are shown."
    end,
  },
}

function inferno.optionCommand(name, rest)
  local opt = inferno.mudletOptions[name]
  local word = (rest or ""):lower()
  if word ~= "" then
    local value = opt.words[word]
    if value == nil then
      inferno.say(opt.usage)
      return
    end
    setConfig(opt.setting, value)
  end
  inferno.speechSay(opt.say(getConfig(opt.setting)))
end

function inferno.sayVolumes()
  inferno.say("General " .. Gv .. ", music " .. Mv .. ", ambience " .. Av .. ".")
end

-- Kinds can be shortened: g, m, a.
inferno.volumeKinds = {
  general = "general", g = "general",
  music = "music", m = "music",
  ambience = "ambience", a = "ambience", amb = "ambience",
}

function inferno.setVolume(kind, level)
  level = inferno.clampVolume(level)
  if kind == "general" then
    Gv = level
  elseif kind == "music" then
    Mv = level
    ppi.slideVol(Mv, music_id, 300)
  else
    Av = level
    ppi.slideVol(Av, amb_id, 300)
  end
  if save_vols then
    save_vols()
  end
end

function inferno.volumeCommand(rest)
  if rest == "" then
    inferno.sayVolumes()
    return
  end
  -- up, down and next use the soundpack's own functions, as the
  -- MUSHclient F5, F6 and F7 keys did.
  local step = rest:lower()
  if step == "up" then
    adjust_vol(5)
    return
  elseif step == "down" then
    adjust_vol(-5)
    return
  elseif step == "next" then
    cycle_volume_options()
    return
  end
  local word, number = rest:lower():match("^(%a+)%s+(%d+)$")
  local kind = word and inferno.volumeKinds[word]
  if not kind then
    inferno.say("Type: mud volume up, down or next, or general, music or ambience then a number from 0 to 100")
    return
  end
  inferno.setVolume(kind, tonumber(number))
  inferno.sayVolumes()
end

function inferno.test()
  if path == "" then
    inferno.say("No sound folder set. Type: mud sounds <folder>")
    return
  end
  local file = path .. "general/beep.ogg"
  if ppi.play(file, 0, 0, Gv) == 0 then
    inferno.say("Can't find " .. file)
  else
    inferno.say("Playing test beep.")
  end
end

------------------------------------------------------------------
-- Start up
------------------------------------------------------------------
inferno.loadSettings()
inferno.say("InfernoMOO soundpack " .. inferno.version .. " loaded. Type: mud help")
if inferno.settings.autoLog and startLogging then
  startLogging(true)
end
if path == "" then
  inferno.say("Set your sound folder first. Type: mud sounds <folder>")
end
