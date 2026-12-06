"""Turn MUSHclient plugin triggers and script into Mudlet package parts.

Used by build.py. Every function here is plain text in, text out, so the
tests can check each step on its own.
"""

import re
from dataclasses import dataclass
from pathlib import Path
from xml.etree import ElementTree as ET

# MUSHclient "send to" values the soundpack uses.
SEND_WORLD = "0"
SEND_SPEEDWALK = "11"  # one trigger has Lua here by mistake; run it as script
SEND_SCRIPT = "12"
SEND_SCRIPT_AFTER_OMIT = "14"
SCRIPT_TARGETS = {SEND_SPEEDWALK, SEND_SCRIPT, SEND_SCRIPT_AFTER_OMIT}

REGEX_SPECIAL = set("\\^$.|?*+()[]{}")


@dataclass
class Trigger:
    match: str
    regexp: bool
    ignore_case: bool
    enabled: bool
    sequence: int
    order: int
    group: str
    send_to: str
    send: str
    omit: bool
    keep_evaluating: bool


def read_plugin(path):
    """Parse a MUSHclient plugin or world file into its XML root."""
    text = Path(path).read_text(encoding="iso-8859-1")
    # ElementTree can't handle the DOCTYPE line; drop everything before it.
    if "<!DOCTYPE muclient>" in text:
        text = text.split("<!DOCTYPE muclient>", 1)[1]
    return ET.fromstring(text)


read_world = read_plugin


def read_triggers(root):
    triggers = []
    for i, t in enumerate(root.findall("./triggers/trigger")):
        send_el = t.find("send")
        triggers.append(Trigger(
            match=t.get("match", ""),
            regexp=t.get("regexp") == "y",
            ignore_case=t.get("ignore_case") == "y",
            enabled=t.get("enabled") == "y",
            sequence=int(t.get("sequence", "100")),
            order=i,
            group=t.get("group", ""),
            send_to=t.get("send_to", SEND_WORLD),
            send=(send_el.text or "") if send_el is not None else "",
            omit=t.get("omit_from_output") == "y",
            keep_evaluating=t.get("keep_evaluating") == "y",
        ))
    # MUSHclient tries triggers by sequence, lowest first, then file order.
    triggers.sort(key=lambda t: (t.sequence, t.order))
    return triggers


def wildcard_to_regex(match):
    """MUSHclient wildcard pattern -> regex. '*' matches anything; the
    pattern must match the whole line."""
    out = ["^"]
    for ch in match:
        if ch == "*":
            out.append("(.*?)")
        elif ch in REGEX_SPECIAL:
            out.append("\\" + ch)
        else:
            out.append(ch)
    out.append("$")
    return "".join(out)


def trigger_regex(t):
    regex = t.match if t.regexp else wildcard_to_regex(t.match)
    if t.ignore_case:
        regex = "(?i)" + regex
    return regex


def _wildcard_expr(n):
    # MUSHclient %0 is the whole match, %1 the first group. Mudlet's
    # matches[1] is the whole match, matches[2] the first group.
    return f"(matches[{n + 1}] or \"\")"


def _split_literal(quote, body):
    """A Lua string literal body that may hold %N -> a Lua expression."""
    parts = []
    pos = 0
    for m in re.finditer(r"%(\d)", body):
        if m.start() > pos:
            parts.append(quote + body[pos:m.start()] + quote)
        parts.append(_wildcard_expr(int(m.group(1))))
        pos = m.end()
    if pos < len(body):
        parts.append(quote + body[pos:] + quote)
    if len(parts) == 1:
        return parts[0]
    # Brackets keep it one value wherever the string stood.
    return "(" + " .. ".join(parts) + ")"


def replace_wildcards(code):
    """Turn MUSHclient %1-style wildcards inside Lua string literals into
    Mudlet matches[] lookups. Code outside strings is left alone."""
    out = []
    i = 0
    n = len(code)
    while i < n:
        c = code[i]
        if code.startswith("--", i):
            j = code.find("\n", i)
            j = n if j < 0 else j
            out.append(code[i:j])
            i = j
        elif c in "\"'":
            j = i + 1
            while j < n and code[j] != c:
                j += 2 if code[j] == "\\" else 1
            body = code[i + 1:j]
            if re.search(r"%\d", body):
                out.append(_split_literal(c, body))
            else:
                out.append(code[i:j + 1])
            i = j + 1
        else:
            out.append(c)
            i += 1
    return "".join(out)


def fix_paths(code):
    """Sound paths built from the MUSHclient folder -> the sound folder
    setting ('path'). Also mends two old paths that left out 'inferno/'."""
    return re.sub(r'GetInfo\("?56"?\)\s*\.\.\s*"/?worlds/(?:inferno/)?',
                  'path .. "', code, flags=re.IGNORECASE)


def sound_names(plugin_text):
    """Every sound the soundpack names in full, as path.."folder/name.ogg".
    Names built at run time (path.."npcs/"..gender.."/howl.ogg", or with
    %N wildcards) are left out, since they depend on the game."""
    text = fix_paths(plugin_text)
    names = re.findall(r'path\s*\.\.\s*"([^"%]+\.(?:ogg|wav|mp3))"(?!\s*\.\.)',
                       text, re.IGNORECASE)
    return sorted(set(names))


def lua_long_string(text):
    """Wrap text in a Lua long string that can't be closed by its content."""
    level = 0
    while f"]{'=' * level}]" in text:
        level += 1
    eq = "=" * level
    return f"[{eq}[{text}]{eq}]"


def _code_outside_strings(code):
    """Lua code with string literals and comments taken out."""
    out = []
    i, n = 0, len(code)
    while i < n:
        c = code[i]
        if code.startswith("--", i):
            j = code.find("\n", i)
            i = n if j < 0 else j
        elif c in "\"'":
            j = i + 1
            while j < n and code[j] != c:
                j += 2 if code[j] == "\\" else 1
            i = j + 1
        else:
            out.append(c)
            i += 1
    return "".join(out)


def script_code(send):
    """MUSHclient send-to-script text -> Mudlet Lua.

    Wildcards inside strings become matches[] lookups. If a wildcard is
    used as bare code (like area=%1), MUSHclient pasted the text in before
    running it; inferno.run does the same at run time."""
    if re.search(r"%\d", _code_outside_strings(send)):
        return f"inferno.run({lua_long_string(fix_paths(send.strip()))})"
    return fix_paths(replace_wildcards(send)).strip()


def world_sends(send):
    """MUSHclient send-to-world text -> one Mudlet send() per line."""
    lines = []
    for line in send.splitlines():
        if not line.strip():
            continue
        escaped = line.replace("\\", "\\\\").replace('"', '\\"')
        lines.append(f"send({_split_literal(chr(34), escaped)})")
    return lines


def trigger_script(t):
    """The Lua a Mudlet trigger runs for this MUSHclient trigger."""
    keep = "true" if t.keep_evaluating else "false"
    lines = [f"if not inferno.claim({keep}) then return end"]
    if t.omit and t.send_to != SEND_SCRIPT:
        lines.append("deleteLine()")
    if t.send.strip():
        if t.send_to in SCRIPT_TARGETS:
            lines.append(script_code(t.send))
        else:
            lines.extend(world_sends(t.send))
    if t.omit and t.send_to == SEND_SCRIPT:
        lines.append("deleteLine()")
    return "\n".join(lines)


@dataclass
class Alias:
    match: str
    regexp: bool
    enabled: bool
    send_to: str
    send: str


def read_aliases(root):
    """The plugin's aliases, leaving out its own help alias."""
    aliases = []
    for a in root.findall("./aliases/alias"):
        if a.get("script"):
            continue  # InfernoMOO:help, which shows MUSHclient plugin info
        send_el = a.find("send")
        aliases.append(Alias(
            match=a.get("match", ""),
            regexp=a.get("regexp") == "y",
            enabled=a.get("enabled") == "y",
            send_to=a.get("send_to", SEND_WORLD),
            send=(send_el.text or "") if send_el is not None else "",
        ))
    return aliases


def alias_regex(a):
    return a.match if a.regexp else wildcard_to_regex(a.match)


def alias_script(a):
    if a.send_to in SCRIPT_TARGETS:
        return script_code(a.send)
    return "\n".join(world_sends(a.send))


# MUSHclient keypad names -> Qt key codes. Only the Num Lock on keys:
# with Num Lock off, NVDA uses the keypad for its review cursor.
KEYPAD_CODES = {
    "0": 0x30, "1": 0x31, "2": 0x32, "3": 0x33, "4": 0x34,
    "5": 0x35, "6": 0x36, "7": 0x37, "8": 0x38, "9": 0x39,
    ".": 0x2E, "/": 0x2F, "*": 0x2A, "-": 0x2D, "+": 0x2B,
}


def read_keypad(world_root):
    """(key name, command) for each keypad key with a command."""
    keys = []
    for k in world_root.findall("./keypad/key"):
        name = k.get("name", "")
        send_el = k.find("send")
        command = (send_el.text or "").strip() if send_el is not None else ""
        if name in KEYPAD_CODES and command:
            keys.append((name, command))
    return keys


def trigger_name(t):
    label = t.match if len(t.match) <= 70 else t.match[:67] + "..."
    return f"[{t.group}] {label}" if t.group else label


def read_main_script(root):
    """The plugin's main <script> block, made ready for Mudlet."""
    scripts = root.findall("./script")
    if not scripts:
        return ""
    code = scripts[0].text or ""
    drop = re.compile(
        r"^\s*(PPI\s*=\s*require|ppi\s*=\s*PPI\.Load|require\s*\"wait\"|"
        r"path\s*=\s*GetInfo|AcceleratorTo\(|Accelerator\()")
    kept = [line for line in code.splitlines() if not drop.match(line)]
    code = "\n".join(kept).strip("\n")
    code = fix_paths(code)
    # MUSHclient called OnPluginInstall when the plugin loaded.
    if "function OnPluginInstall" in code:
        code += "\n\nOnPluginInstall()\n"
    return code
