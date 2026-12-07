-- Channel history for Mudlet, ported from MUSHclient's channel_history
-- plugin. The soundpack adds messages with history_add CATEGORY=MESSAGE;
-- keys and commands read them back through the screen reader.

inferno = inferno or {}
local h = inferno.history or {}
inferno.history = h

h.messages = h.messages or {}      -- category -> list of {message, time}
h.indices = h.indices or {}        -- category -> message being read (0 = none yet)
h.categories = h.categories or {}  -- categories in order
h.current = h.current or 0         -- index into categories, 0 = none chosen
h.presses = h.presses or {}        -- Alt+number -> {time, count}, for copy and paste
h.MAX = 1000
h.PRESS_TIMEOUT = 0.5              -- seconds between presses of the same Alt+number

-- Seconds, with fractions where Mudlet offers them.
function h.now()
  if getEpoch then
    return getEpoch()
  end
  return os.time()
end

-- Say something through the screen reader, as MUSHclient's tts_interrupt did.
function h.say(text)
  if announce then
    announce(text)
  else
    echo(text .. "\n")
  end
end

------------------------------------------------------------------
-- Settings: spoken timestamps (on unless turned off)
------------------------------------------------------------------
function h.timestampsOn()
  return GetVariable("timestamps") ~= "false"
end

function h.toggleTimestamps()
  if h.timestampsOn() then
    SetVariable("timestamps", "false")
    h.say("Timestamps will no longer be spoken after messages.")
  else
    SetVariable("timestamps", "true")
    h.say("Timestamps will now be spoken after messages.")
  end
end

------------------------------------------------------------------
-- Adding
------------------------------------------------------------------
function h.add(category, message)
  if h.messages[category] == nil then
    h.messages[category] = {}
    h.indices[category] = 0
    table.insert(h.categories, category)
  end
  local list = h.messages[category]
  table.insert(list, { message = message, time = h.now() })
  if #list > h.MAX then
    table.remove(list, 1)
    if h.indices[category] > 1 then
      h.indices[category] = h.indices[category] - 1
    end
  end
  if inferno.background and inferno.background.channelMessage then
    inferno.background.channelMessage(category, message)
  end
end

-- "history_add CATEGORY=MESSAGE", as the soundpack's triggers write it.
function h.addCommand(text)
  local category, message = text:match("^[Hh]istory_add (%w[%w ]*)=(.*)$")
  if category then
    h.add(category, message)
  end
end

------------------------------------------------------------------
-- Reading
------------------------------------------------------------------
function h.relativeTime(t)
  if t < 1 then
    return "just now"
  elseif t < 60 then
    return math.ceil(t) .. " seconds ago"
  elseif t < 3600 then
    return math.floor(t / 60) .. " minutes " .. math.ceil(math.fmod(t, 60)) .. " seconds ago"
  elseif t < 86400 then
    return math.floor(t / 3600) .. " hours " .. math.floor((t % 3600) / 60) .. " minutes ago"
  end
  local days = math.floor(t / 86400)
  local hours = math.floor((t - 86400 * days) / 3600)
  local minutes = math.floor((t - 86400 * days - 3600 * hours) / 60)
  return days .. " days, " .. hours .. " hours, and " .. minutes .. " minutes ago"
end

function h.sayMessage(prefix, m)
  local text = prefix .. " " .. m.message
  if h.timestampsOn() then
    if m.message:match("[%w]$") then
      text = text .. "."
    end
    text = text .. " " .. h.relativeTime(h.now() - m.time)
  end
  h.say(text)
end

-- The current category's name and messages, or nil after saying why not.
function h.currentList()
  if #h.categories == 0 then
    h.say("No categories.")
    return nil
  end
  if h.current == 0 then
    h.say("No category selected.")
    return nil
  end
  local name = h.categories[h.current]
  return name, h.messages[name]
end

function h.sayCategory()
  local name = h.categories[h.current]
  if h.indices[name] == 0 then
    h.indices[name] = 1
  end
  h.say(name .. ": " .. h.indices[name] .. " of " .. #h.messages[name])
end

function h.nextCategory(step)
  if #h.categories == 0 then
    h.say("No categories.")
    return
  end
  h.current = h.current + step
  if h.current > #h.categories then
    h.current = 1
  elseif h.current < 1 then
    h.current = #h.categories
  end
  h.sayCategory()
end

-- Move through messages: positive step goes newer, negative goes older.
-- A step of 0 repeats the current message.
function h.move(step)
  local name, list = h.currentList()
  if not name then
    return
  end
  if h.indices[name] == 0 then
    h.indices[name] = #list
  end
  local index = h.indices[name] + step
  local prefix = ""
  if index > #list then
    index = #list
    prefix = "Bottom: "
  elseif index < 1 then
    index = 1
    prefix = "Top: "
  end
  h.indices[name] = index
  h.sayMessage(prefix, list[index])
end

-- Alt+1 to Alt+0: read the 1st to 10th newest message. Press twice
-- quickly to copy it, three times to paste it into the input line.
function h.get(item)
  local prefix = ""
  if #h.categories == 0 then
    h.say("No categories.")
    return
  end
  if h.current == 0 then
    for i, name in ipairs(h.categories) do
      if name == "all" then
        h.current = i
      end
    end
    if h.current > 0 then
      prefix = "Switching to all."
    else
      h.current = 1
      prefix = "Switching to " .. h.categories[1] .. ". Use alt left and right arrows to change."
    end
  end
  local list = h.messages[h.categories[h.current]]
  if #list < item then
    h.say("No message.")
    return
  end
  local now = h.now()
  local press = h.presses[item]
  if press and now - press.time < h.PRESS_TIMEOUT then
    press.count = math.min(press.count + 1, 3)
  else
    press = { count = 1 }
    h.presses[item] = press
  end
  press.time = now

  local m = list[#list + 1 - item]
  if press.count == 1 then
    h.sayMessage(prefix, m)
  elseif press.count == 2 then
    setClipboardText(m.message)
    h.say("Copied.")
  else
    appendCmdLine(m.message)
    h.say("Pasted.")
  end
end

function h.copy()
  local name, list = h.currentList()
  if not name then
    return
  end
  if h.indices[name] == 0 then
    h.indices[name] = #list
  end
  setClipboardText(list[h.indices[name]].message)
  h.say("Copied.")
end

------------------------------------------------------------------
-- Arranging categories
------------------------------------------------------------------
function h.moveCategory(direction)
  local name = h.currentList()
  if not name then
    return
  end
  table.remove(h.categories, h.current)
  if direction == "right" then
    h.current = h.current + 1
    if h.current > #h.categories + 1 then
      h.current = 1
    end
  else
    h.current = h.current - 1
    if h.current < 1 then
      h.current = #h.categories + 1
    end
  end
  table.insert(h.categories, h.current, name)
  h.say("Moved.")
end

function h.deleteCategory()
  local name = h.currentList()
  if not name then
    return
  end
  h.messages[name] = nil
  h.indices[name] = nil
  table.remove(h.categories, h.current)
  if #h.categories == 0 then
    h.current = 0
    h.say("No more categories.")
    return
  end
  if h.current > #h.categories then
    h.current = 1
  end
  h.say(h.categories[h.current])
end

-- Write the category to a text file and open it, as MUSHclient's
-- notepad window did.
function h.openInEditor()
  local name, list = h.currentList()
  if not name then
    return
  end
  local lines = { "Showing " .. #list .. " messages:" }
  for _, m in ipairs(list) do
    if h.timestampsOn() then
      table.insert(lines, "[" .. os.date("%c", math.floor(m.time)) .. "] " .. m.message)
    else
      table.insert(lines, m.message)
    end
  end
  local file = getMudletHomeDir() .. "/history_" .. name:gsub("[^%w]", "_") .. ".txt"
  local out = io.open(file, "w")
  if not out then
    h.say("Can't write " .. file)
    return
  end
  out:write(table.concat(lines, "\r\n") .. "\r\n")
  out:close()
  openUrl("file:///" .. file)
end

------------------------------------------------------------------
-- Typed commands: history WORD (see mud help)
------------------------------------------------------------------
h.commands = {
  next = function() h.move(1) end,
  prev = function() h.move(-1) end,
  ["next10"] = function() h.move(10) end,
  ["prev10"] = function() h.move(-10) end,
  last = function() h.move(2000) end,
  first = function() h.move(-2000) end,
  ["repeat"] = function() h.move(0) end,
  nextchannel = function() h.nextCategory(1) end,
  prevchannel = function() h.nextCategory(-1) end,
  moveright = function() h.moveCategory("right") end,
  moveleft = function() h.moveCategory("left") end,
  delete = function() h.deleteCategory() end,
  copy = function() h.copy() end,
  open = function() h.openInEditor() end,
  timestamps = function() h.toggleTimestamps() end,
}

function h.command(args)
  args = (args or ""):lower():gsub("%s+", "")
  local number = tonumber(args)
  if number and number >= 1 and number <= 10 then
    h.get(number)
  elseif h.commands[args] then
    h.commands[args]()
  else
    inferno.say("Type: mud help, to see the history commands.")
  end
end
