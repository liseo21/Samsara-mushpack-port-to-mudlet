-- InfernoMOO soundpack: updater.
-- New versions are on the GitHub repository's Releases page. "mud update"
-- checks for one; "mud update install" downloads it and reinstalls the
-- package inside Mudlet, keeping your settings. Sounds are downloaded only
-- when you have none, or the release has newer ones.
-- "mud update auto on" (off at first) checks when Mudlet opens, and only
-- tells you; it never installs by itself.

inferno.update = inferno.update or {}
local u = inferno.update

u.repo = "liseo21/Samsara-mushpack-port-to-mudlet"
u.releases = "https://github.com/" .. u.repo .. "/releases"
u.versionUrl = u.releases .. "/latest/download/version.txt"
u.packageUrl = u.releases .. "/latest/download/InfernoMOO.mpackage"

local function home()
  return (getMudletHomeDir():gsub("\\", "/"))
end

function u.file(name)
  return home() .. "/" .. name
end

------------------------------------------------------------------
-- Small helpers
------------------------------------------------------------------
local function sameFile(a, b)
  return tostring(a):gsub("\\", "/"):lower() == tostring(b):gsub("\\", "/"):lower()
end

local function readFile(name)
  local f = io.open(name, "rb")
  if not f then
    return nil
  end
  local text = f:read("*a")
  f:close()
  return text
end

local function writeFile(name, text)
  local f = io.open(name, "wb")
  if not f then
    return false
  end
  f:write(text)
  f:close()
  return true
end

-- "version=0.22" lines into a table.
function u.parseInfo(text)
  local info = {}
  for key, value in tostring(text):gmatch("([%w_]+)%s*=%s*([^\r\n]*)") do
    info[key:lower()] = value:gsub("%s+$", "")
  end
  if not (info.version and info.version:match("^%d+[%d%.]*$")) then
    return nil
  end
  info.sounds = tonumber(info.sounds) or 0
  return info
end

-- True if version a is newer than version b. Each part is compared as a
-- number, as the versions here count up 0.9, 0.10, ... 0.21, 0.22.
function u.newer(a, b)
  local pa, pb = {}, {}
  for n in tostring(a):gmatch("%d+") do pa[#pa + 1] = tonumber(n) end
  for n in tostring(b):gmatch("%d+") do pb[#pb + 1] = tonumber(n) end
  for i = 1, math.max(#pa, #pb) do
    local x, y = pa[i] or 0, pb[i] or 0
    if x ~= y then
      return x > y
    end
  end
  return false
end

-- Delete a folder and everything in it.
function u.removeTree(dir)
  dir = dir:gsub("/$", "")
  if lfs.attributes(dir, "mode") ~= "directory" then
    return
  end
  for name in lfs.dir(dir) do
    if name ~= "." and name ~= ".." then
      local full = dir .. "/" .. name
      if lfs.attributes(full, "mode") == "directory" then
        u.removeTree(full)
      else
        os.remove(full)
      end
    end
  end
  lfs.rmdir(dir)
end

-- The sounds version in a sound folder (0 if it doesn't say).
function u.soundsVersionIn(folder)
  return tonumber((readFile(folder .. "sounds_version.txt") or ""):match("%d+")) or 0
end

------------------------------------------------------------------
-- Downloads, one at a time
------------------------------------------------------------------
function u.listen()
  if u.handlers then
    return
  end
  u.handlers = {
    registerAnonymousEventHandler("sysDownloadDone", "inferno.update.downloadDone"),
    registerAnonymousEventHandler("sysDownloadError", "inferno.update.downloadError"),
    registerAnonymousEventHandler("sysUnzipDone", "inferno.update.unzipDone"),
    registerAnonymousEventHandler("sysUnzipError", "inferno.update.unzipError"),
  }
end

-- done(ok, message) is called once, when the file is saved or it failed.
function u.download(url, file, seconds, done)
  if u.pending then
    done(false, "another download is still going")
    return
  end
  u.listen()
  os.remove(file)
  local job = { file = file, done = done }
  u.pending = job
  -- Give up if Mudlet never says it finished.
  job.timer = tempTimer(seconds, function()
    if u.pending == job then
      u.pending = nil
      done(false, "it took too long")
    end
  end)
  local ok, err = pcall(downloadFile, file, url)
  if not ok then
    u.finish(job, false, tostring(err))
  end
end

function u.finish(job, ok, message)
  if u.pending ~= job then
    return
  end
  u.pending = nil
  if job.timer then
    killTimer(job.timer)
  end
  job.done(ok, message)
end

function u.downloadDone(_, file)
  local job = u.pending
  if job and job.file and sameFile(file, job.file) then
    u.finish(job, true)
  end
end

function u.downloadError(_, message, file)
  local job = u.pending
  -- Newer Mudlets say which file failed; older ones don't.
  if job and job.file and (file == nil or sameFile(file, job.file)) then
    u.finish(job, false, tostring(message))
  end
end

function u.unzip(zip, folder, done)
  if not unzipAsync then
    done(false, "this Mudlet can't unzip files; update Mudlet")
    return
  end
  u.listen()
  local job = { zip = zip, done = done }
  u.pending = job
  job.timer = tempTimer(600, function()
    if u.pending == job then
      u.pending = nil
      done(false, "it took too long")
    end
  end)
  local ok, err = pcall(unzipAsync, zip, folder)
  if not ok then
    u.finish(job, false, tostring(err))
  end
end

function u.unzipDone(_, zip)
  local job = u.pending
  if job and job.zip and sameFile(zip, job.zip) then
    u.finish(job, true)
  end
end

function u.unzipError(_, zip)
  local job = u.pending
  if job and job.zip and sameFile(zip, job.zip) then
    u.finish(job, false, "the sounds file couldn't be unzipped")
  end
end

------------------------------------------------------------------
-- Checking
------------------------------------------------------------------
-- Fetch the newest release's version file. done(info) or done(nil, why).
function u.fetchInfo(done)
  local file = u.file("inferno_update_version.txt")
  u.download(u.versionUrl, file, 60, function(ok, message)
    local info = ok and u.parseInfo(readFile(file))
    os.remove(file)
    if info then
      done(info)
    else
      done(nil, ok and "the release has no version file" or message)
    end
  end)
end

-- quietly: only speak if there's a newer version (for checking at start).
function u.check(quietly)
  if not quietly then
    inferno.say("Checking for updates.")
  end
  u.fetchInfo(function(info, why)
    if not info then
      if not quietly then
        inferno.say("Couldn't check for updates: " .. tostring(why))
      end
    elseif u.newer(info.version, inferno.version) then
      inferno.say("Version " .. info.version .. " is ready (you have " .. inferno.version
        .. "). Type mud update install.")
    elseif not quietly then
      inferno.say("You have the newest version, " .. inferno.version .. ".")
    end
  end)
end

------------------------------------------------------------------
-- Installing
------------------------------------------------------------------
-- Sounds are needed if you use the package's sounds (no folder of your
-- own) and have none, or the release has a newer set.
function u.soundsNeeded(info)
  if inferno.settings.soundFolder ~= "" then
    return false
  end
  local have = nil
  if inferno.folderExists(inferno.packageSounds) then
    have = inferno.packageSounds
  elseif inferno.folderExists(inferno.keptSounds) then
    have = inferno.keptSounds
  end
  if not have then
    return info.soundsurl ~= nil and info.soundsurl ~= ""
  end
  return info.sounds > u.soundsVersionIn(have) and (info.soundsurl or "") ~= ""
end

function u.install()
  if u.pending then
    inferno.say("An update is already going.")
    return
  end
  inferno.say("Checking for updates.")
  u.fetchInfo(function(info, why)
    if not info then
      inferno.say("Couldn't check for updates: " .. tostring(why))
      return
    end
    if u.newer(info.version, inferno.version) then
      inferno.say("Downloading version " .. info.version .. ".")
    else
      inferno.say("You have the newest version, " .. inferno.version .. ". Downloading it again.")
    end
    local package = u.file("InfernoMOO-update.mpackage")
    u.download(u.packageUrl, package, 300, function(ok, message)
      if not ok or (readFile(package) or ""):sub(1, 2) ~= "PK" then
        os.remove(package)
        inferno.say("Couldn't download the update: " .. tostring(message or "it isn't a package"))
        return
      end
      if u.soundsNeeded(info) then
        u.installSounds(info, function(soundsOk)
          if soundsOk then
            u.reinstall(package, true)
          else
            os.remove(package)
          end
        end)
      else
        u.reinstall(package, false)
      end
    end)
  end)
end

-- Download the sounds and unzip them into the kept sounds folder.
function u.installSounds(info, done)
  inferno.say("Downloading the sounds. They're big, so this takes a while.")
  local zip = u.file("InfernoMOO-sounds.zip")
  u.download(info.soundsurl, zip, 3600, function(ok, message)
    if not ok then
      os.remove(zip)
      inferno.say("Couldn't download the sounds: " .. tostring(message))
      done(false)
      return
    end
    inferno.say("Unpacking the sounds.")
    lfs.mkdir((inferno.keptSounds:gsub("/$", "")))
    u.unzip(zip, inferno.keptSounds, function(unzipped, why)
      os.remove(zip)
      if not unzipped then
        inferno.say("Couldn't unpack the sounds: " .. tostring(why))
        done(false)
        return
      end
      writeFile(inferno.keptSounds .. "sounds_version.txt", tostring(info.sounds) .. "\n")
      done(true)
    end)
  end)
end

-- Swap the package for the new one. Sounds and the speech helper are
-- stopped first, so none of the package's files are in use.
function u.reinstall(package, newSounds)
  inferno.say("Installing. The soundpack will say when it's loaded.")
  stopSounds()
  if inferno.background then
    inferno.background.stop()
  end
  tempTimer(2, function()
    -- The package's own sounds move out, unless new ones were just
    -- downloaded (then the old ones go with the old package).
    if not newSounds and inferno.folderExists(inferno.packageSounds) then
      u.removeTree(inferno.keptSounds)
      os.rename((inferno.packageSounds:gsub("/$", "")), (inferno.keptSounds:gsub("/$", "")))
    end
    uninstallPackage("InfernoMOO")
    local ok, err = installPackage(package)
    os.remove(package)
    if ok == false then
      echo("[Inferno] Couldn't install the update: " .. tostring(err) .. "\n")
    end
  end)
end

------------------------------------------------------------------
-- "mud update ..."
------------------------------------------------------------------
function u.command(rest)
  local word = rest:lower()
  if word == "" or word == "check" then
    u.check(false)
  elseif word == "install" then
    u.install()
  elseif word == "auto" then
    inferno.say("Checking for updates when Mudlet opens is "
      .. (inferno.settings.updateAuto and "on" or "off") .. ".")
  elseif word == "auto on" or word == "auto off" then
    inferno.settings.updateAuto = (word == "auto on")
    inferno.saveSettings()
    inferno.say(word == "auto on"
      and "Mudlet will check for updates when it opens, and only tell you."
      or "Mudlet won't check for updates by itself.")
  else
    inferno.say("Type: mud update, mud update install, or mud update auto on or off")
  end
end

-- Checking at start, when turned on.
function u.startup()
  if inferno.settings.updateAuto then
    tempTimer(10, function() u.check(true) end)
  end
end

u.startup()
