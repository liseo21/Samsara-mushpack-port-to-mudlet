-- Substitutions, from MUSHclient's MushReader: change what NVDA says for
-- a line, or skip it. Off unless turned on with "mud subst on".
--
-- Mudlet reads game text itself and can't change a line before reading
-- it. So while substitutions are on, the soundpack does the reading:
-- Mudlet's "Announce incoming text" is turned off, and each batch of new
-- lines is announced here, changed or skipped as you asked. Lines the
-- soundpack hides are never read. "mud subst off" gives the reading back
-- to Mudlet, as before.

inferno = inferno or {}
inferno.reader = inferno.reader or {}
local r = inferno.reader

r.pending = r.pending or {}

local function settings()
  local s = inferno.settings
  s.subst = s.subst or {}
  s.subst.lines = s.subst.lines or {}
  if s.subst.speaking == nil then
    s.subst.speaking = true
  end
  return s.subst
end

-- Substitutions on: the soundpack reads game text.
function r.on()
  return inferno.settings.subst ~= nil and inferno.settings.subst.on == true
end

-- Reading game text, while substitutions are on (tts turns this on/off).
function r.speaking()
  return settings().speaking
end

function r.setSpeaking(on)
  settings().speaking = on
  inferno.saveSettings()
end

------------------------------------------------------------------
-- Noticing hidden lines: the soundpack's triggers hide lines with
-- deleteLine(), so wrap it to mark the line as hidden.
------------------------------------------------------------------
if not inferno.mudletDeleteLine then
  inferno.mudletDeleteLine = deleteLine
end

function deleteLine(...)
  if r.current then
    r.current.hidden = true
  end
  if inferno.background and inferno.background.lineHidden then
    inferno.background.lineHidden()
  end
  if inferno.quiet and inferno.quiet.lineHidden then
    inferno.quiet.lineHidden()
  end
  return inferno.mudletDeleteLine(...)
end

------------------------------------------------------------------
-- Reading: each new line is noted (by the first trigger), and a moment
-- later, after the soundpack's triggers have run, the batch is read.
------------------------------------------------------------------
-- What to say for a line: the line, its substitution, or nil to skip.
function r.spoken(text)
  if not text:find("%S") then
    return nil
  end
  local sub = settings().lines[text]
  if sub == nil then
    return text
  elseif sub == "!skip" then
    return nil
  end
  return sub
end

function r.flush()
  r.timer = nil
  local batch = r.pending
  r.pending = {}
  r.current = nil
  if not (r.on() and r.speaking()) then
    return
  end
  local said = {}
  for _, entry in ipairs(batch) do
    if not entry.hidden then
      local words = r.spoken(entry.text)
      if words then
        said[#said + 1] = words
      end
    end
  end
  if #said > 0 and announce then
    announce(table.concat(said, "\n"), "all")
  end
end

-- Called by the first trigger on every line (see inferno.newLine).
function r.noteLine(text)
  if not r.on() then
    return
  end
  r.current = { text = text or "" }
  r.pending[#r.pending + 1] = r.current
  if not r.timer then
    r.timer = tempTimer(0, function() inferno.reader.flush() end)
  end
end

-- The soundpack's own messages, read while it does the reading.
function r.sayMessage(text)
  if r.on() and r.speaking() and announce then
    announce(text, "all")
  end
end

------------------------------------------------------------------
-- Turning substitutions on and off
------------------------------------------------------------------
function r.setOn(on)
  local s = settings()
  if on == (s.on == true) then
    return
  end
  if on and getConfig and setConfig then
    -- Remember Mudlet's own reading, to give it back later.
    s.mudletAnnounced = getConfig("announceIncomingText") and true or false
    setConfig("announceIncomingText", false)
  elseif not on and setConfig then
    setConfig("announceIncomingText", s.mudletAnnounced ~= false)
  end
  s.on = on
  inferno.saveSettings()
end

------------------------------------------------------------------
-- "mud subst ..." (the same words as MushReader's subst command)
------------------------------------------------------------------
local function say(text)
  if announce then
    announce(text)
  end
  echo("[Inferno] " .. text .. "\n")
end

function r.command(args)
  args = args or ""
  local word, rest = args:match("^%s*(%S*)%s*(.-)$")
  word = (word or ""):lower()
  local s = settings()
  if word == "" then
    local count = 0
    for _ in pairs(s.lines) do
      count = count + 1
    end
    say("Substitutions are " .. (r.on() and "on" or "off") .. ", with " .. count .. " saved.")
  elseif word == "on" then
    r.setOn(true)
    say("Substitutions on. The soundpack now reads game text.")
  elseif word == "off" then
    r.setOn(false)
    say("Substitutions off. Mudlet reads game text again.")
  elseif word == "add" then
    local line, words = rest:match("^(.-)==(.*)$")
    if not line or line == "" then
      say("Type: mud subst add LINE==WORDS, or LINE==!skip to silence it.")
      return
    end
    s.lines[line] = words
    inferno.saveSettings()
    if words == "!skip" then
      say("OK, that line will be skipped.")
    else
      say("OK, substitution added.")
    end
    if not r.on() then
      say("Substitutions are off. Type: mud subst on")
    end
  elseif word == "remove" then
    if s.lines[rest] == nil then
      say("No substitution found for that line.")
    else
      s.lines[rest] = nil
      inferno.saveSettings()
      say("Substitution removed.")
    end
  elseif word == "list" then
    local lines = {}
    for line, words in pairs(s.lines) do
      lines[#lines + 1] = line .. "==" .. words
    end
    table.sort(lines)
    if #lines == 0 then
      say("No substitutions.")
    else
      echo(table.concat(lines, "\n") .. "\n")
      if announce then
        announce(#lines .. " substitutions: " .. table.concat(lines, ". "))
      end
    end
  elseif word == "clear" then
    s.lines = {}
    inferno.saveSettings()
    say("Substitutions cleared.")
  else
    say("Type: mud subst on, off, add LINE==WORDS, remove LINE, list or clear.")
  end
end
