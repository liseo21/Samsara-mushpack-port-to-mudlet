"""Build the InfernoMOO Mudlet package.

Usage:  py converter/build.py
Makes:  build/InfernoMOO.mpackage  (install it in Mudlet's Package Manager)

        py converter/build.py --with-sounds [--sounds FOLDER]
Also makes build/InfernoMOO-with-sounds.mpackage, with the sounds inside
(as .mp3, which Mudlet on Windows can play), so no sound folder needs
setting. FOLDER defaults to the project's sounds folder. Converting to
.mp3 needs soundfile: py -m pip install --user soundfile

        py converter/build.py --sounds-zip [--sounds FOLDER]
Also makes build/InfernoMOO-sounds.zip, the sounds alone, for a release
(see tools/release.py); "mud update install" downloads and unpacks it.
"""

import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))
import convert  # noqa: E402

VERSION = "0.24"
PACKAGE = "InfernoMOO"
# Count this up whenever the sounds change, so "mud update install"
# downloads them again. Releases with the same number share one sounds file.
SOUNDS_VERSION = 2
# Where releases are published (tools/release.py) and the updater looks.
REPO = "liseo21/Samsara-mushpack-port-to-mudlet"

ROOT = Path(__file__).resolve().parent.parent
HELPERS = ROOT / "mudlet" / "helpers.lua"
HISTORY = ROOT / "mudlet" / "history.lua"
LINES = ROOT / "mudlet" / "lines.lua"
READER = ROOT / "mudlet" / "reader.lua"
BACKGROUND = ROOT / "mudlet" / "background.lua"
QUIET = ROOT / "mudlet" / "quiet.lua"
UPDATE = ROOT / "mudlet" / "update.lua"
# The background speech helper and NVDA's 32-bit controller file, put in
# the package's helper folder (Mudlet unpacks it into the profile).
HELPER = ROOT / "mudlet" / "helper"
# The original MUSHclient files, copied from the MUSHclient soundpack.
MUSHCLIENT = ROOT / "mushclient"
SOURCE_PLUGIN = MUSHCLIENT / "inferno_moo.xml"
SOURCE_WORLD = MUSHCLIENT / "Inferno.MCL"
BUILD = ROOT / "build"
# The MUSHclient soundpack's sounds, used by --with-sounds.
SOUNDS = ROOT / "sounds"
SOUND_TYPES = {".ogg", ".wav", ".mp3"}

# Trigger pattern kinds in Mudlet's package format.
PATTERN_REGEX = "1"
PATTERN_LUA = "4"

# Qt key codes and modifiers, as Mudlet stores keys.
KEY_F5 = 0x01000034
KEY_F6 = 0x01000035
KEY_F7 = 0x01000036
KEY_F12 = 0x0100003B
KEY_RETURN = 0x01000004
KEY_DELETE = 0x01000007
KEY_HOME = 0x01000010
KEY_END = 0x01000011
KEY_LEFT = 0x01000012
KEY_UP = 0x01000013
KEY_RIGHT = 0x01000014
KEY_DOWN = 0x01000015
KEY_PAGE_UP = 0x01000016
KEY_PAGE_DOWN = 0x01000017
KEY_SPACE = 0x20
KEY_T = 0x54
MOD_NONE = 0
MOD_SHIFT = 0x02000000
MOD_CTRL = 0x04000000
MOD_ALT = 0x08000000
MOD_KEYPAD = 0x20000000


def _history(word):
    return f'inferno.command("history {word}")'


# Channel history keys, the same as MUSHclient's channel_history plugin.
HISTORY_KEYS = [
    ("Alt+Down next message", KEY_DOWN, MOD_ALT, _history("next")),
    ("Alt+Up previous message", KEY_UP, MOD_ALT, _history("prev")),
    ("Alt+Page Down 10 newer", KEY_PAGE_DOWN, MOD_ALT, _history("next10")),
    ("Alt+Page Up 10 older", KEY_PAGE_UP, MOD_ALT, _history("prev10")),
    ("Alt+End newest message", KEY_END, MOD_ALT, _history("last")),
    ("Alt+Home oldest message", KEY_HOME, MOD_ALT, _history("first")),
    ("Alt+Space repeat message", KEY_SPACE, MOD_ALT, _history("repeat")),
    ("Alt+Right next channel", KEY_RIGHT, MOD_ALT, _history("nextchannel")),
    ("Alt+Left previous channel", KEY_LEFT, MOD_ALT, _history("prevchannel")),
    ("Alt+Shift+Right move channel right", KEY_RIGHT, MOD_ALT | MOD_SHIFT, _history("moveright")),
    ("Alt+Shift+Left move channel left", KEY_LEFT, MOD_ALT | MOD_SHIFT, _history("moveleft")),
    ("Alt+Shift+Delete delete channel", KEY_DELETE, MOD_ALT | MOD_SHIFT, _history("delete")),
    ("Alt+Shift+Space copy message", KEY_SPACE, MOD_ALT | MOD_SHIFT, _history("copy")),
    ("Alt+Shift+Enter open channel", KEY_RETURN, MOD_ALT | MOD_SHIFT, _history("open")),
    ("Alt+Shift+T timestamps on or off", KEY_T, MOD_ALT | MOD_SHIFT, _history("timestamps")),
] + [
    (f"Alt+{n % 10} message {n}", 0x30 + n % 10, MOD_ALT, _history(str(n)))
    for n in range(1, 11)
]

# Recent lines of output, as in MUSHclient's output_functions plugin.
LINES_KEYS = [
    (f"Ctrl+{n % 10} line {n}", 0x30 + n % 10, MOD_CTRL, f'inferno.command("lines {n}")')
    for n in range(1, 11)
]

def _review(word):
    return f'inferno.command("review {word}")'


# Review cursor, as in MUSHclient's output_functions plugin.
REVIEW_KEYS = [
    ("Ctrl+Shift+U previous line", ord("U"), MOD_CTRL | MOD_SHIFT, _review("prev")),
    ("Ctrl+Shift+I current line", ord("I"), MOD_CTRL | MOD_SHIFT, _review("current")),
    ("Ctrl+Shift+O next line", ord("O"), MOD_CTRL | MOD_SHIFT, _review("next")),
    ("Ctrl+Shift+Y top line", ord("Y"), MOD_CTRL | MOD_SHIFT, _review("top")),
    ("Ctrl+Shift+N bottom line", ord("N"), MOD_CTRL | MOD_SHIFT, _review("bottom")),
    ("Ctrl+Shift+H which line", ord("H"), MOD_CTRL | MOD_SHIFT, _review("where")),
    ("Ctrl+Shift+Space select", KEY_SPACE, MOD_CTRL | MOD_SHIFT, _review("select")),
    ("Ctrl+Shift+Alt+Space select without line breaks", KEY_SPACE,
     MOD_CTRL | MOD_SHIFT | MOD_ALT, _review("selectspace")),
    ("Ctrl+Shift+Alt+S snapshot", ord("S"), MOD_CTRL | MOD_SHIFT | MOD_ALT,
     _review("snapshot")),
]

# The MUSHclient soundpack's keys. Each also has a typed command (see
# "mud help"); power and feint are the game's own commands.
KEYS = [
    ("F5 volume down", KEY_F5, MOD_NONE, 'inferno.command("volume down")'),
    ("F6 volume up", KEY_F6, MOD_NONE, 'inferno.command("volume up")'),
    ("F7 choose volume", KEY_F7, MOD_NONE, 'inferno.command("volume next")'),
    ("Ctrl+Shift+M music on or off", ord("M"), MOD_CTRL | MOD_SHIFT,
     'inferno.command("music toggle")'),
    ("Ctrl+Shift+A ambience on or off", ord("A"), MOD_CTRL | MOD_SHIFT,
     'inferno.command("ambience toggle")'),
    ("Ctrl+Shift+Alt+U check for updates", ord("U"), MOD_CTRL | MOD_SHIFT | MOD_ALT,
     'inferno.command("update")'),
    ("Shift+Enter power", KEY_RETURN, MOD_SHIFT, 'expandAlias("power")'),
    ("Ctrl+Shift+Enter feint", KEY_RETURN, MOD_CTRL | MOD_SHIFT, 'expandAlias("feint")'),
    # MushReader's speech on/off key.
    ("Ctrl+Shift+F12 speech on or off", KEY_F12, MOD_CTRL | MOD_SHIFT,
     'inferno.command("speech toggle")'),
    ("Ctrl+Shift+L logging on or off", ord("L"), MOD_CTRL | MOD_SHIFT,
     'inferno.command("log toggle")'),
    ("Ctrl+Alt+Enter stop speech on Enter", KEY_RETURN, MOD_CTRL | MOD_ALT,
     'inferno.command("interrupt toggle")'),
] + HISTORY_KEYS + LINES_KEYS + REVIEW_KEYS


def text_el(parent, tag, text=""):
    el = ET.SubElement(parent, tag)
    el.text = text
    return el


def script_el(parent, name, code, folder=False):
    tag = "ScriptGroup" if folder else "Script"
    el = ET.SubElement(parent, tag, isActive="yes", isFolder="yes" if folder else "no")
    text_el(el, "name", name)
    text_el(el, "packageName")
    text_el(el, "script", code)
    ET.SubElement(el, "eventHandlerList")
    return el


def alias_el(parent, name, regex, code, folder=False, active=True):
    tag = "AliasGroup" if folder else "Alias"
    el = ET.SubElement(parent, tag, isActive="yes" if active else "no",
                       isFolder="yes" if folder else "no")
    text_el(el, "name", name)
    text_el(el, "script", code)
    text_el(el, "command")
    text_el(el, "packageName")
    text_el(el, "regex", regex)
    return el


def key_el(parent, name, code, modifier, script, folder=False):
    tag = "KeyGroup" if folder else "Key"
    el = ET.SubElement(parent, tag, isActive="yes", isFolder="yes" if folder else "no")
    text_el(el, "name", name)
    text_el(el, "packageName")
    text_el(el, "script", script)
    text_el(el, "command")
    text_el(el, "keyCode", str(code))
    text_el(el, "keyModifier", str(modifier))
    return el


def trigger_el(parent, name, pattern, kind, code, active=True, folder=False):
    tag = "TriggerGroup" if folder else "Trigger"
    el = ET.SubElement(
        parent, tag,
        isActive="yes" if active else "no",
        isFolder="yes" if folder else "no",
        isTempTrigger="no", isMultiline="no", isPerlSlashGOption="no",
        isColorizerTrigger="no", isFilterTrigger="no", isSoundTrigger="no",
        isColorTrigger="no", isColorTriggerFg="no", isColorTriggerBg="no")
    text_el(el, "name", name)
    text_el(el, "script", code)
    text_el(el, "triggerType", "0")
    text_el(el, "conditonLineDelta", "0")  # Mudlet's own spelling
    text_el(el, "mStayOpen", "0")
    text_el(el, "mCommand")
    text_el(el, "packageName")
    text_el(el, "mFgColor", "#ff0000")
    text_el(el, "mBgColor", "#ffff00")
    text_el(el, "mSoundFile")
    text_el(el, "colorTriggerFgColor", "#000000")
    text_el(el, "colorTriggerBgColor", "#000000")
    codes = ET.SubElement(el, "regexCodeList")
    kinds = ET.SubElement(el, "regexCodePropertyList")
    if pattern is not None:
        text_el(codes, "string", pattern)
        text_el(kinds, "integer", kind)
    return el


def add_triggers(package, triggers):
    group = trigger_el(package, PACKAGE, None, None, "", folder=True)
    # Runs first on every line, so each line starts unclaimed.
    trigger_el(group, "new line (keep first)", "return true", PATTERN_LUA,
               "inferno.newLine()")
    for t in triggers:
        trigger_el(group, convert.trigger_name(t), convert.trigger_regex(t),
                   PATTERN_REGEX, convert.trigger_script(t), active=t.enabled)


def sound_list_lua():
    """Lua for every sound the soundpack names, for "mud sounds missing"."""
    text = SOURCE_PLUGIN.read_text(encoding="latin-1")
    names = convert.sound_names(text)
    body = ",\n".join(f"  {convert.lua_long_string(n)}" for n in names)
    return ("-- Every sound the soundpack names in full (made by build.py).\n"
            "inferno.soundNames = {\n" + body + "\n}\n")


# Game lines the MUSHclient soundpack had no sound for, added here so the
# original file stays as it was: (regex, sequence, Lua to run). Triggers
# with a higher sequence run later, and only if no earlier trigger took the
# line, so a catch-all at 1000 never doubles a sound the soundpack has.
STAIRS = 'ppi.play(path.."steps/stairs.ogg",0,0,Gv)'
CORP_SENT = ('ppi.play(path.."com/corp.ogg",0,0,Gv)\n'
             'Execute("history_add all=[%1] You: %3")\n'
             'Execute("history_add %1=You: %3")')
EXTRA_TRIGGERS = [
    # Any going up or down stairs without its own sound, for example
    # "You head down the stairs." (the soundpack only had "up").
    (r"^You (?:head|climb|go|walk|step|run|hurry|make your way|start)\b"
     r".*\b(?:up|down)\b.*\b(?:stairs?|staircase|stairway|stairwell|steps)\b",
     1000, STAIRS, "moves"),
    # Your own corp chat message, like '[ BOTA ]: You say, "hi"'. The
    # soundpack only had a sound for other people's ("Bob says").
    (r'^\[ (.+?) \]: You (say|ask|exclaim)\b(?:, "(.*)")?',
     900, CORP_SENT, "com"),
]
# Your own message on a corp rank channel, like '[ BOTA ] [s]: You say,
# "hi"': (letter, sound, history name), as for other people's messages.
RANK_CHANNELS = [
    ("s", "shopkeep", "shopkeeps"),
    ("m", "manager", "managers"),
    ("h", "holder", "holders"),
    ("b", "board", "board"),
]
EXTRA_TRIGGERS += [
    (r'^\[ (.+?) \] \[' + letter + r'\]: You (say|ask|exclaim)\b(?:, "(.*)")?',
     900,
     f'ppi.play(path.."com/{sound}.ogg",0,0,Gv)\n'
     f'Execute("history_add all=[{history}] You: %3")\n'
     f'Execute("history_add {history}=You: %3")',
     "com")
    for letter, sound, history in RANK_CHANNELS
]


def extra_triggers(start):
    return [convert.Trigger(match=regex, regexp=True, ignore_case=False,
                            enabled=True, sequence=sequence, order=start + i,
                            group=group, send_to="12", send=code,
                            omit=False, keep_evaluating=False)
            for i, (regex, sequence, code, group) in enumerate(EXTRA_TRIGGERS)]


# Soundpack trigger patterns changed here, so the original file stays as it
# was: {original match: new match}.
TRIGGER_FIXES = {
    # Corp deaths ("[ Black Hand ]: Bob was killed by ..."): the soundpack
    # only matched one-word corp names.
    r"^\[\s*\w+\s*\]: (\w+ was killed by .* in .*\.)$":
        r"^\[\s*[^\]]+?\s*\]: (\w+ was killed by .* in .*\.)$",
}


def fix_triggers(triggers):
    for t in triggers:
        t.match = TRIGGER_FIXES.get(t.match, t.match)
    return triggers


# Soundpack aliases that run the soundpack's own code instead. "ss"
# stopped music and ambience with ppi.stop(0); this stops them the same way
# but remembers them, so they can stay off or start again.
ALIAS_SCRIPTS = {
    "ss": "inferno.stopAllLoops()",
}


def make_package_xml():
    helpers = HELPERS.read_text(encoding="utf-8").replace("@VERSION@", VERSION)
    plugin = convert.read_plugin(SOURCE_PLUGIN)
    triggers = fix_triggers(convert.read_triggers(plugin))
    triggers += extra_triggers(len(triggers))
    triggers.sort(key=lambda t: (t.sequence, t.order))
    main_script = convert.read_main_script(plugin)

    root = ET.Element("MudletPackage", version="1.001")
    add_triggers(ET.SubElement(root, "TriggerPackage"), triggers)
    ET.SubElement(root, "TimerPackage")

    aliases = ET.SubElement(root, "AliasPackage")
    group = alias_el(aliases, PACKAGE, "", "", folder=True)
    # Commands start with "mud" ("mud help"); the older "inferno help" and
    # so on still work.
    alias_el(group, "mud command", r"^(?:mud|inferno)(?:\s+(.*))?$",
             "inferno.command(matches[2])")
    # MUSHclient's channel history let you type "timestamp" too.
    alias_el(group, "timestamp", r"(?i)^(?:history_)?timestamps?$",
             'inferno.command("history timestamps")')
    # MushReader's "tts" turned speech on or off. "tts on", "tts off" and
    # "tts status" do the same as "mud speech on" and so on.
    alias_el(group, "tts", r"(?i)^tts(?:\s+(\S+))?\s*$",
             'local word = matches[2]\n'
             'if not word or word == "" then word = "toggle" end\n'
             'inferno.command("speech " .. word)')
    for a in convert.read_aliases(plugin):
        script = ALIAS_SCRIPTS.get(a.match) or convert.alias_script(a)
        alias_el(group, a.match, convert.alias_regex(a), script, active=a.enabled)

    ET.SubElement(root, "ActionPackage")

    scripts = ET.SubElement(root, "ScriptPackage")
    sgroup = script_el(scripts, PACKAGE, "", folder=True)
    script_el(sgroup, "helpers", helpers)
    script_el(sgroup, "sound list", sound_list_lua())
    script_el(sgroup, "substitutions", READER.read_text(encoding="utf-8"))
    script_el(sgroup, "background speech", BACKGROUND.read_text(encoding="utf-8"))
    script_el(sgroup, "quiet lines", QUIET.read_text(encoding="utf-8"))
    script_el(sgroup, "updater", UPDATE.read_text(encoding="utf-8"))
    script_el(sgroup, "channel history", HISTORY.read_text(encoding="utf-8"))
    script_el(sgroup, "recent lines", LINES.read_text(encoding="utf-8"))
    script_el(sgroup, "soundpack", main_script)

    keys = ET.SubElement(root, "KeyPackage")
    kgroup = key_el(keys, PACKAGE, 0, 0, "", folder=True)
    for name, code, modifier, script in KEYS:
        key_el(kgroup, name, code, modifier, script)
    world = convert.read_world(SOURCE_WORLD)
    for name, command in convert.read_keypad(world):
        key_el(kgroup, f"Keypad {name}: {command}", convert.KEYPAD_CODES[name],
               MOD_KEYPAD, f"expandAlias({convert.lua_long_string(command)})")

    help_pkg = ET.SubElement(root, "HelpPackage")
    text_el(help_pkg, "helpURL")

    ET.indent(root)
    body = ET.tostring(root, encoding="unicode")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            "<!DOCTYPE MudletPackage>\n" + body + "\n")


def sound_files(folder):
    """Every sound under folder, as (file, name inside the package)."""
    folder = Path(folder)
    for f in sorted(folder.rglob("*")):
        if f.is_file() and f.suffix.lower() in SOUND_TYPES:
            yield f, "sounds/" + f.relative_to(folder).as_posix()


def build(out_dir=BUILD, sounds=None):
    """Make the package. With sounds (a folder), make the one with sounds
    inside instead; it keeps the package name, so Mudlet unpacks them to
    <profile>/InfernoMOO/sounds/."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    name = f"{PACKAGE}-with-sounds" if sounds else PACKAGE
    target = out_dir / f"{name}.mpackage"
    config = (f'mpackage = "{PACKAGE}"\n'
              f'author = "InfernoMOO BOTA Corporation, ported to Mudlet"\n'
              f'version = "{VERSION}"\n'
              f'title = "InfernoMOO soundpack"\n')
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("config.lua", config)
        z.writestr(f"{PACKAGE}.xml", make_package_xml())
        for f in sorted(HELPER.iterdir()):
            z.write(f, "helper/" + f.name)
        if sounds:
            # Sounds are already squeezed; storing them is faster.
            for f, inside in sound_files(sounds):
                played, name = playable(f, inside, out_dir / "mp3")
                z.write(played, name, compress_type=zipfile.ZIP_STORED)
                # The same sound levelled, for "mud sounds even on".
                even, name = even_copy(f, inside, out_dir / "mp3")
                z.write(even, name, compress_type=zipfile.ZIP_STORED)
            z.writestr("sounds/sounds_version.txt", f"{SOUNDS_VERSION}\n")
    return target


def sounds_zip_name():
    return f"{PACKAGE}-sounds-{SOUNDS_VERSION}.zip"


def sounds_tag():
    """The release that holds this sounds version's zip."""
    return f"sounds-{SOUNDS_VERSION}"


def build_sounds_zip(sounds, out_dir=BUILD):
    """The sounds alone, for "mud update install" to unpack into the
    profile's InfernoMOO-sounds folder (so no "sounds/" at the front)."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / sounds_zip_name()
    with zipfile.ZipFile(target, "w", zipfile.ZIP_STORED) as z:
        for f, inside in sound_files(sounds):
            played, name = playable(f, inside, out_dir / "mp3")
            z.write(played, name[len("sounds/"):])
            even, name = even_copy(f, inside, out_dir / "mp3")
            z.write(even, name[len("sounds/"):])
        z.writestr("sounds_version.txt", f"{SOUNDS_VERSION}\n")
    return target


def version_text():
    """version.txt, attached to each release; the updater reads it."""
    url = (f"https://github.com/{REPO}/releases/download/"
           f"{sounds_tag()}/{sounds_zip_name()}")
    return f"version={VERSION}\nsounds={SOUNDS_VERSION}\nsoundsurl={url}\n"


def _soundfile():
    try:
        import soundfile
    except ImportError:
        sys.exit("Converting the sounds to .mp3 needs soundfile: "
                 "py -m pip install --user soundfile")
    return soundfile


def playable(f, inside, cache):
    """Mudlet on Windows can't play .ogg, so give an .mp3 copy instead,
    made once and kept in cache. The soundpack plays the .mp3 when it's
    asked for the .ogg."""
    if f.suffix.lower() != ".ogg":
        return f, inside
    inside = inside[:-4] + ".mp3"
    mp3 = cache / inside
    if not mp3.exists() or mp3.stat().st_mtime < f.stat().st_mtime:
        soundfile = _soundfile()
        mp3.parent.mkdir(parents=True, exist_ok=True)
        data, rate = soundfile.read(str(f))
        soundfile.write(str(mp3), data, rate, format="MP3")
    return mp3, inside


# Even volume ("mud sounds even on"): every sound is levelled so its loud
# part is about this loud (dB below full scale), without its peak going
# over EVEN_PEAK_DB. The middle of the soundpack's sounds is about -20.
EVEN_TARGET_DB = -20.0
EVEN_PEAK_DB = -1.0


def loudness_db(data, rate):
    """How loud a sound is: the average level of its loudest 30%, in 50 ms
    pieces, so silence before or after doesn't count."""
    import numpy as np
    mono = data.mean(axis=1) if data.ndim > 1 else data
    win = max(1, int(rate * 0.05))
    pieces = len(mono) // win
    if pieces == 0:
        levels = np.array([np.sqrt(np.mean(mono ** 2))]) if len(mono) else np.array([0.0])
    else:
        levels = np.sqrt(np.mean(mono[: pieces * win].reshape(pieces, win) ** 2, axis=1))
    levels = np.sort(levels)[::-1]
    loud = float(np.mean(levels[: max(1, int(len(levels) * 0.3))]))
    return 20 * np.log10(max(loud, 1e-9))


def peak_db(data):
    import numpy as np
    return 20 * np.log10(max(float(np.max(np.abs(data))) if data.size else 0.0, 1e-9))


def even_gain_db(data, rate):
    """How much to turn a sound up (or down, if negative) for even volume."""
    return min(EVEN_TARGET_DB - loudness_db(data, rate), EVEN_PEAK_DB - peak_db(data))


def even_copy(f, inside, cache):
    """The levelled copy of a sound, as (file, name inside the package),
    under sounds/even/; made once and kept in cache. A file that can't be
    read goes in unchanged."""
    out_inside = "sounds/even/" + inside[len("sounds/"):]
    ext = f.suffix.lower()
    if ext == ".ogg":
        out_inside = out_inside[:-4] + ".mp3"
    out = cache / out_inside
    if not out.exists() or out.stat().st_mtime < f.stat().st_mtime:
        soundfile = _soundfile()
        try:
            data, rate = soundfile.read(str(f))
        except Exception:
            return f, out_inside
        data = data * 10 ** (even_gain_db(data, rate) / 20)
        out.parent.mkdir(parents=True, exist_ok=True)
        soundfile.write(str(out), data, rate, format="WAV" if ext == ".wav" else "MP3")
    return out, out_inside


def main(args):
    out = build()
    print(f"Built {out}")
    if "--with-sounds" in args:
        folder = SOUNDS
        if "--sounds" in args:
            i = args.index("--sounds")
            if i + 1 >= len(args):
                print("--sounds needs a folder")
                return 1
            folder = Path(args[i + 1])
        if not folder.is_dir():
            print(f"Sound folder not found: {folder}")
            return 1
        out = build(sounds=folder)
        count = sum(1 for _ in sound_files(folder))
        print(f"Built {out} with {count} sounds")
    if "--sounds-zip" in args:
        folder = SOUNDS
        if "--sounds" in args:
            i = args.index("--sounds")
            if i + 1 >= len(args):
                print("--sounds needs a folder")
                return 1
            folder = Path(args[i + 1])
        if not folder.is_dir():
            print(f"Sound folder not found: {folder}")
            return 1
        print(f"Built {build_sounds_zip(folder)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
