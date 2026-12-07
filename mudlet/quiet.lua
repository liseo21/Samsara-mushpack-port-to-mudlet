-- Quiet lines: save the game lines no sound played for, so sounds can be
-- added for them (in build.py's EXTRA_TRIGGERS). Off unless turned on with
-- "mud quiet on". Each line is saved once, to quiet_lines.txt in the
-- profile.

inferno = inferno or {}
inferno.quiet = inferno.quiet or {}
local q = inferno.quiet

q.pending = q.pending or {}

function q.file()
  return getMudletHomeDir() .. "/quiet_lines.txt"
end

function q.on()
  return inferno.settings.quiet == true
end

-- The lines already saved, so none is saved twice.
function q.saved()
  if not q.seen then
    q.seen, q.count = {}, 0
    local f = io.open(q.file(), "r")
    if f then
      for text in f:lines() do
        if not q.seen[text] then
          q.seen[text] = true
          q.count = q.count + 1
        end
      end
      f:close()
    end
  end
  return q.seen
end

------------------------------------------------------------------
-- Noting lines: each new line is noted (by the first trigger); a sound
-- played or the line hidden while the soundpack's triggers run marks it.
-- A moment later, the unmarked ones are saved.
------------------------------------------------------------------
function q.noteLine(text)
  if not q.on() then
    return
  end
  q.current = { text = text or "" }
  q.pending[#q.pending + 1] = q.current
  if not q.timer then
    q.timer = tempTimer(0, function() inferno.quiet.flush() end)
  end
end

-- Called by ppi.play: the line being handled has a sound.
function q.soundPlayed()
  if q.current then
    q.current.sounded = true
  end
end

-- Called by deleteLine (wrapped in reader.lua): the line is hidden.
function q.lineHidden()
  if q.current then
    q.current.hidden = true
  end
end

function q.flush()
  q.timer = nil
  local batch = q.pending
  q.pending = {}
  q.current = nil
  if not q.on() then
    return
  end
  local seen = q.saved()
  local new = {}
  for _, entry in ipairs(batch) do
    local text = entry.text:gsub("%s+$", "")
    if not entry.sounded and not entry.hidden and text:find("%a")
        and not seen[text] then
      seen[text] = true
      q.count = q.count + 1
      new[#new + 1] = text
    end
  end
  if #new > 0 then
    local f = io.open(q.file(), "a")
    if f then
      f:write(table.concat(new, "\n") .. "\n")
      f:close()
    end
  end
end

------------------------------------------------------------------
-- "mud quiet ..."
------------------------------------------------------------------
function q.command(rest)
  local word = (rest or ""):lower()
  if word == "" then
    q.saved()
    inferno.speechSay("Saving quiet lines is " .. (q.on() and "on" or "off")
      .. ", with " .. q.count .. " lines saved.")
  elseif word == "on" or word == "off" then
    inferno.settings.quiet = (word == "on")
    inferno.saveSettings()
    inferno.speechSay(word == "on"
      and "Saving lines with no sound. Type mud quiet open to read them."
      or "Not saving quiet lines.")
  elseif word == "open" then
    q.saved()
    if q.count == 0 then
      inferno.speechSay("No quiet lines saved yet.")
      return
    end
    openUrl("file:///" .. q.file())
  elseif word == "clear" then
    local f = io.open(q.file(), "w")
    if f then
      f:close()
    end
    q.seen, q.count = {}, 0
    inferno.speechSay("Quiet lines cleared.")
  else
    inferno.say("Type: mud quiet, mud quiet on, mud quiet off, mud quiet open, or mud quiet clear")
  end
end
