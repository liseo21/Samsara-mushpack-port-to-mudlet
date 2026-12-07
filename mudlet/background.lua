-- Background speech: read game text through NVDA while Mudlet isn't the
-- window in front, as MUSHclient's MushReader did. Off unless turned on
-- with "mud background channels" or "mud background all".
--
-- Mudlet can't tell when it isn't in front, and its own reading (through
-- the screen reader) stops when another window is. So a small helper
-- (helper/speak.ps1, which comes with the package) runs quietly beside
-- Mudlet: the soundpack sends it lines, and it speaks them through NVDA
-- only while another window is in front, so nothing is read twice. If
-- NVDA isn't running it uses a Windows voice.

inferno = inferno or {}
inferno.background = inferno.background or {}
local b = inferno.background

b.pending = b.pending or {}
b.modes = { off = true, channels = true, all = true }

function b.mode()
  local mode = inferno.settings.background
  if b.modes[mode] then
    return mode
  end
  return "off"
end

------------------------------------------------------------------
-- The helper
------------------------------------------------------------------
-- 32-bit PowerShell, because NVDA's controller file that comes with the
-- package is the 32-bit one.
function b.powershell()
  local windows = (os.getenv("WINDIR") or "C:\\Windows"):gsub("\\", "/")
  return windows .. "/SysWOW64/WindowsPowerShell/v1.0/powershell.exe"
end

function b.helperFile()
  return getMudletHomeDir():gsub("\\", "/") .. "/InfernoMOO/helper/speak.ps1"
end

-- Start the helper if it isn't running. Returns true if it is.
function b.start()
  if b.helper and b.helper.isRunning and b.helper:isRunning() then
    return true
  end
  if getOS() ~= "windows" or not spawn then
    return false
  end
  if not io.exists(b.helperFile()) or not io.exists(b.powershell()) then
    return false
  end
  local ok, helper = pcall(spawn, function() end, b.powershell(),
    "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass",
    "-File", b.helperFile())
  if ok and helper then
    b.helper = helper
    return true
  end
  return false
end

function b.stop()
  if b.helper and b.helper.close then
    pcall(function() b.helper:close() end)
  end
  b.helper = nil
end

-- Send one line to the helper, which speaks it if Mudlet isn't in front.
function b.send(text)
  text = (text or ""):gsub("[%c]", " ")
  if not text:find("%S") or not b.start() then
    return
  end
  pcall(function() b.helper:send(text .. "\n") end)
end

------------------------------------------------------------------
-- What gets sent
------------------------------------------------------------------
-- "all": every game line the soundpack doesn't hide. Each new line is
-- noted (by the first trigger) and sent a moment later, after the
-- soundpack's triggers have run and maybe hidden it.
function b.flush()
  b.timer = nil
  local batch = b.pending
  b.pending = {}
  b.current = nil
  if b.mode() ~= "all" then
    return
  end
  for _, entry in ipairs(batch) do
    if not entry.hidden then
      b.send(entry.text)
    end
  end
end

-- Called by the first trigger on every line (see inferno.newLine).
function b.noteLine(text)
  if b.mode() ~= "all" then
    return
  end
  b.current = { text = text or "" }
  b.pending[#b.pending + 1] = b.current
  if not b.timer then
    b.timer = tempTimer(0, function() inferno.background.flush() end)
  end
end

-- The soundpack's hidden lines (deleteLine, wrapped in reader.lua).
function b.lineHidden()
  if b.current then
    b.current.hidden = true
  end
end

-- "channels": channel messages, pages and mail, as channel history gets
-- them. The soundpack adds each to "all" with its channel's name, so only
-- that copy is sent.
function b.channelMessage(category, message)
  if b.mode() == "channels" and category == "all" then
    b.send(message)
  end
end

------------------------------------------------------------------
-- "mud background ..."
------------------------------------------------------------------
b.descriptions = {
  off = "Background speech off.",
  channels = "Background speech reads channels, pages and mail while Mudlet isn't in front.",
  all = "Background speech reads all game text while Mudlet isn't in front.",
}

function b.command(rest)
  local word = (rest or ""):lower()
  if word == "" then
    inferno.speechSay(b.descriptions[b.mode()])
    return
  end
  if not b.modes[word] then
    inferno.say("Type: mud background off, mud background channels, or mud background all")
    return
  end
  inferno.settings.background = word
  inferno.saveSettings()
  if word == "off" then
    b.stop()
  elseif not b.start() then
    inferno.say("Can't start background speech: it needs Windows, and the package's helper folder.")
    return
  end
  inferno.speechSay(b.descriptions[word])
end

-- Start the helper when the soundpack loads, if background speech is on.
if b.mode() ~= "off" then
  b.start()
end
