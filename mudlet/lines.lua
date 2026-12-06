-- Recent lines: Ctrl+1 to Ctrl+0 read the newest lines of output.
-- A port of the Line_Get part of MUSHclient's output_functions plugin.
-- Press once to read, twice quickly to copy, three times to paste into
-- the input line.

inferno = inferno or {}
inferno.lines = inferno.lines or {}
local l = inferno.lines

l.presses = l.presses or {}
l.PRESS_TIMEOUT = 0.4 -- seconds, as in MUSHclient
l.LOOK_BACK = 200     -- how many lines back to search for non-blank ones

local function now()
  if getEpoch then
    return getEpoch()
  end
  return os.time()
end

local function say(text)
  if announce then
    announce(text)
  else
    echo(text .. "\n")
  end
end

-- The Nth newest line of output that isn't blank, or nil. skip: a Lua
-- pattern for a typed command Mudlet may have echoed as the newest line,
-- left out.
function l.recent(n, skip)
  local count = getLineCount()
  local from = math.max(0, count - l.LOOK_BACK)
  local lines = getLines(from, count) or {}
  local found = 0
  for i = #lines, 1, -1 do
    local text = lines[i]
    local filled = text and text:find("%S")
    if filled and skip then
      -- Only the newest non-blank line can be the echoed command.
      local echoed = text:find(skip)
      skip = nil
      if echoed then
        filled = false
      end
    end
    if filled then
      found = found + 1
      if found == n then
        return text
      end
    end
  end
  return nil
end

-- How many times this key was pressed quickly in a row (1, 2 or 3).
function l.pressCount(n)
  local t = now()
  local press = l.presses[n]
  if press and t - press.time < l.PRESS_TIMEOUT then
    press.count = math.min(press.count + 1, 3)
  else
    press = { count = 1 }
    l.presses[n] = press
  end
  press.time = t
  return press.count
end

function l.get(n, skip)
  local text = l.recent(n, skip)
  if not text then
    say("No line.")
    return
  end
  local count = l.pressCount(n)
  if count == 1 then
    say(text)
  elseif count == 2 then
    setClipboardText(text)
    say("Copied.")
  else
    appendCmdLine(text)
    say("Pasted.")
  end
end

-- "mud lines N"
function l.command(args)
  local n = tonumber((args or ""):match("^%s*(%d+)%s*$"))
  if not n or n < 1 or n > 10 then
    inferno.say("Type: mud lines N, where N is 1 to 10 (1 is the newest line).")
    return
  end
  -- Typed as "mud lines 2" or "inferno lines 2".
  l.get(n, "%f[%a]%a+ lines%s+%d+%s*$")
end

------------------------------------------------------------------
-- Review cursor: move through the output line by line without leaving
-- the input line. The rest of MUSHclient's output_functions plugin.
------------------------------------------------------------------
inferno.review = inferno.review or {}
local r = inferno.review

-- r.line: the line the cursor is on (Mudlet counts from 0), or nil to
-- start at the newest line. r.selectFrom: where a selection started.

local function lineText(i)
  local got = getLines(i, i + 1)
  return got and got[1] or ""
end

local function filled(i)
  return lineText(i):find("%S") ~= nil
end

-- The nearest non-blank line from i going in step (-1 or 1), or nil.
local function nearest(i, step)
  local count = getLineCount()
  while i >= 0 and i < count do
    if filled(i) then
      return i
    end
    i = i + step
  end
  return nil
end

local function newest()
  return nearest(getLineCount() - 1, -1)
end

local function oldest()
  return nearest(0, 1)
end

-- The cursor, kept inside the output (lines can be dropped from the top).
local function cursor()
  local count = getLineCount()
  if r.line == nil or r.line >= count then
    r.line = newest()
  elseif r.line < 0 then
    r.line = oldest()
  end
  return r.line
end

function r.move(step)
  local at = cursor()
  if not at then
    say("No output.")
    return
  end
  local to = nearest(at + step, step)
  if to then
    r.line = to
    say(lineText(to))
  else
    say((step < 0 and "Top: " or "Bottom: ") .. lineText(at))
  end
end

function r.current()
  local at = cursor()
  if not at then
    say("No output.")
    return
  end
  say(lineText(at))
end

function r.top()
  r.line = oldest()
  if not r.line then
    say("No output.")
    return
  end
  say("Top: " .. lineText(r.line))
end

function r.bottom()
  r.line = newest()
  if not r.line then
    say("No output.")
    return
  end
  say("Bottom: " .. lineText(r.line))
end

function r.where()
  local at = cursor()
  if not at then
    say("No output.")
    return
  end
  say("Line " .. (at + 1) .. " of " .. getLineCount())
end

-- First press starts a selection at the cursor; the next copies from
-- there to the cursor. joiner: "\n" for line breaks, " " for none.
function r.select(joiner)
  local at = cursor()
  if not at then
    say("No output.")
    return
  end
  if r.selectFrom == nil then
    r.selectFrom = at
    say("Selection start.")
    return
  end
  local from, to = math.min(r.selectFrom, at), math.max(r.selectFrom, at)
  r.selectFrom = nil
  local lines = {}
  for i = from, to do
    lines[#lines + 1] = lineText(i)
  end
  setClipboardText(table.concat(lines, joiner))
  if joiner == " " then
    say("Selection copied without line breaks.")
  else
    say("Selection copied.")
  end
end

-- All the output in a text editor.
function r.snapshot()
  local count = getLineCount()
  local lines = getLines(0, count) or {}
  local file = getMudletHomeDir() .. "/snapshot.txt"
  local out = io.open(file, "w")
  if not out then
    say("Can't write " .. file)
    return
  end
  out:write(table.concat(lines, "\r\n") .. "\r\n")
  out:close()
  say("Opening snapshot.")
  openUrl("file:///" .. file)
end

r.commands = {
  prev = function() r.move(-1) end,
  current = r.current,
  next = function() r.move(1) end,
  top = r.top,
  bottom = r.bottom,
  where = r.where,
  select = function() r.select("\n") end,
  selectspace = function() r.select(" ") end,
  snapshot = r.snapshot,
}

-- "mud review WORD"
function r.command(args)
  local word = (args or ""):match("^%s*(%a*)%s*$")
  local run = word and r.commands[word:lower()]
  if run then
    run()
  else
    inferno.say("Type: mud review prev, current, next, top, bottom, where, select, selectspace or snapshot.")
  end
end
