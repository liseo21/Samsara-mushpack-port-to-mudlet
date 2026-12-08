import importlib.util
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import build  # noqa: E402


class BuildTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.out = build.build(self.tmp.name)
        with zipfile.ZipFile(self.out) as z:
            self.names = z.namelist()
            self.config = z.read("config.lua").decode("utf-8")
            self.xml = z.read("InfernoMOO.xml").decode("utf-8")
        self.root = ET.fromstring(self.xml.split("\n", 2)[2])

    def tearDown(self):
        self.tmp.cleanup()

    def script(self, name):
        for s in self.root.findall(".//ScriptPackage//Script"):
            if s.find("name").text == name:
                return s.find("script").text
        raise AssertionError(f"no script {name}")

    def test_package_files(self):
        self.assertEqual(sorted(self.names), ["InfernoMOO.xml", "config.lua",
                                              "helper/nvdaControllerClient32.dll",
                                              "helper/speak.ps1"])
        self.assertIn('mpackage = "InfernoMOO"', self.config)

    def test_helpers_script_included_with_version(self):
        scripts = self.root.findall(".//ScriptPackage//Script")
        self.assertEqual([s.find("name").text for s in scripts],
                         ["helpers", "sound list", "substitutions", "background speech",
                          "quiet lines", "updater", "channel history",
                          "recent lines", "soundpack"])
        code = scripts[0].find("script").text
        self.assertIn("function ppi.play", code)
        self.assertIn(f'inferno.version = "{build.VERSION}"', code)
        self.assertNotIn("@VERSION@", code)

    def test_inferno_alias_wired_to_command(self):
        aliases = self.root.findall(".//AliasPackage//Alias")
        self.assertEqual(len(aliases), 3 + 14)
        for a in aliases:
            self.assertTrue(a.find("script").text)
            self.assertTrue(a.find("regex").text)
        import re
        regex = aliases[0].find("regex").text
        self.assertEqual(regex, r"^(?:mud|inferno)(?:\s+(.*))?$")
        self.assertEqual(aliases[0].find("script").text, "inferno.command(matches[2])")
        for typed, rest in (("mud help", "help"), ("inferno help", "help"), ("mud", None)):
            self.assertEqual(re.match(regex, typed).group(1), rest)
        for game in ("muddy", "mudhelp", "infernos"):
            self.assertIsNone(re.match(regex, game))

    def test_all_triggers_included_after_new_line_trigger(self):
        triggers = self.root.findall(".//TriggerPackage//Trigger")
        self.assertEqual(len(triggers), 560 + len(build.EXTRA_TRIGGERS) + 1)
        first = triggers[0]
        self.assertEqual(first.find("script").text, "inferno.newLine()")
        self.assertEqual(first.find("regexCodePropertyList/integer").text, build.PATTERN_LUA)
        for t in triggers[1:]:
            self.assertTrue(t.find("script").text.startswith("if not inferno.claim("))
            self.assertEqual(t.find("regexCodePropertyList/integer").text, build.PATTERN_REGEX)

    def test_extra_triggers(self):
        import re
        triggers = self.root.findall(".//TriggerPackage//Trigger")
        patterns = [(t.find("regexCodeList/string").text, t.find("script").text)
                    for t in triggers[1:] if t.get("isActive") == "yes"]
        stairs_regex = build.EXTRA_TRIGGERS[0][0]
        # The catch-all runs last, so lines with their own sound keep it.
        self.assertEqual(patterns[-1][0], stairs_regex)
        self.assertIn(build.STAIRS, patterns[-1][1])
        self.assertIn("inferno.claim(false)", patterns[-1][1])

        def first_sound(line):
            for regex, script in patterns:
                if re.search(regex, line):
                    return re.search(r'path\.\."([^"]+)"', script).group(1)
            return None

        for line, sound in {
            "You head down the stairs.": "steps/stairs.ogg",
            "You head up the stairs.": "steps/stairs.ogg",
            "You climb down the narrow stairs.": "steps/stairs.ogg",
            "You make your way up the staircase.": "steps/stairs.ogg",
            "You head down the twisting concrete stairs to the train station.":
                "steps/stairs spooky.ogg",
            # Your own corp chat message, and other people's.
            '[ BOTA ]: You say, "hi there"': "com/corp.ogg",
            '[ BOTA ]: You ask, "anyone on?"': "com/corp.ogg",
            '[ BOTA ]: Bob says, "hi"': "com/corp.ogg",
            # Your own messages on the corp rank channels.
            '[ BOTA ] [s]: You say, "hi"': "com/shopkeep.ogg",
            '[ Black Hand ] [m]: You ask, "ok?"': "com/manager.ogg",
            '[ BOTA ] [h]: You exclaim, "yes!"': "com/holder.ogg",
            '[ BOTA ] [b]: You say, "vote"': "com/board.ogg",
            '[ BOTA ] [b]: Bob says, "vote"': "com/board.ogg",
            # Corp deaths, for any corp name.
            "[ BOTA ]: Bob was killed by a rat in the sewers.": "com/corp_death.ogg",
            "[ Black Hand ]: Bob was killed by a rat in the sewers.":
                "com/corp_death.ogg",
            "[ Red-Dawn ]: Bob was killed by a rat in the sewers.":
                "com/corp_death.ogg",
        }.items():
            self.assertEqual(first_sound(line), sound, line)
        for line in ("You head up through the gate into the yard.",
                     "Bob heads down the stairs.", "You look at the stairs."):
            self.assertFalse(re.search(stairs_regex, line), line)
        # Every extra trigger's sound is one the soundpack has.
        # Every trigger fix still finds its trigger in the soundpack.
        source = {t.match for t in build.convert.read_triggers(
            build.convert.read_plugin(build.SOURCE_PLUGIN))}
        for old, new in build.TRIGGER_FIXES.items():
            self.assertIn(old, source)
            self.assertIn(new, [p for p, _s in patterns])
        for _line, _seq, code, _group in build.EXTRA_TRIGGERS:
            for name in re.findall(r'path\.\."([^"]+)"', code):
                if build.SOUNDS.exists():
                    self.assertTrue((build.SOUNDS / name).exists(), name)

    def test_trigger_patterns_are_valid_regex(self):
        import re
        for t in self.root.findall(".//TriggerPackage//Trigger")[1:]:
            pattern = t.find("regexCodeList/string").text
            re.compile(pattern)  # Python's regex is close enough to Mudlet's

    def test_soundpack_script_ready_for_mudlet(self):
        code = self.script("soundpack")
        for gone in ("PPI.Load", 'require "wait"', "GetInfo", "Accelerator"):
            self.assertNotIn(gone, code)
        self.assertIn("function adjust_vol", code)
        self.assertTrue(code.rstrip().endswith("OnPluginInstall()"))

    def test_helpers_define_what_triggers_call(self):
        code = build.HELPERS.read_text(encoding="utf-8")
        for name in ("function ppi.play", "function ppi.stop", "function ppi.slideVol",
                     "function Note", "function Send", "function Execute",
                     "function SetVariable", "function GetVariable",
                     "function inferno.claim", "function inferno.newLine"):
            self.assertIn(name, code)

    def test_loops_tagged_apart_from_one_off_sounds(self):
        code = build.HELPERS.read_text(encoding="utf-8")
        # ppi.stop(0) stops only the remembered loops, not one-off sounds.
        stop = code.split("function ppi.stop(", 1)[1].split("\nend", 1)[0]
        self.assertIn("for loopId in pairs(inferno.loops) do", stop)
        self.assertNotIn("stopSounds()", code)
        play = code.split("function ppi.play(", 1)[1].split("\nend", 1)[0]
        self.assertIn("if looping then", play)

    def test_volume_command_uses_soundpack_save(self):
        code = build.HELPERS.read_text(encoding="utf-8")
        soundpack = self.script("soundpack")
        self.assertIn("save_vols()", code)
        self.assertIn("function save_vols", soundpack)
        for var in ("music_id", "amb_id"):
            self.assertIn(var, code)
            self.assertIn(var, soundpack)

    def test_keys_wired_and_listed_in_help(self):
        keys = self.root.findall(".//KeyPackage//Key")
        found = {(int(k.find("keyCode").text), int(k.find("keyModifier").text)):
                 k.find("script").text for k in keys}
        keypad = {key: script for key, script in found.items() if key[1] == 0x20000000}
        self.assertEqual(len(keypad), 15)
        self.assertEqual(keypad[(0x38, 0x20000000)], "expandAlias([[north]])")
        found = {key: script for key, script in found.items() if key[1] != 0x20000000}
        self.assertEqual(len(found), len(build.KEYS), "two keys share a key combination")
        for key, script in {
            (0x01000034, 0): 'inferno.command("volume down")',
            (0x01000035, 0): 'inferno.command("volume up")',
            (0x01000036, 0): 'inferno.command("volume next")',
            (0x01000004, 0x02000000): 'expandAlias("power")',
            (0x01000004, 0x06000000): 'expandAlias("feint")',
            (0x01000015, 0x08000000): 'inferno.command("history next")',
            (0x01000012, 0x08000000): 'inferno.command("history prevchannel")',
            (0x30, 0x08000000): 'inferno.command("history 10")',
            (0x31, 0x08000000): 'inferno.command("history 1")',
            (0x0100003B, 0x06000000): 'inferno.command("speech toggle")',
            (0x31, 0x04000000): 'inferno.command("lines 1")',
            (0x30, 0x04000000): 'inferno.command("lines 10")',
        }.items():
            self.assertEqual(found[key], script)
        code = build.HELPERS.read_text(encoding="utf-8")
        help_block = code.split("inferno.helpText = [[", 1)[1].split("]]", 1)[0]
        for words in ("F5", "F6", "F7", "Shift+Enter", "Ctrl+Shift+Enter", "Ctrl+Shift+F12",
                      "mud volume up", "mud volume down", "mud volume next"):
            self.assertIn(words, help_block)

    def test_volume_steps_call_soundpack_functions(self):
        code = build.HELPERS.read_text(encoding="utf-8")
        soundpack = self.script("soundpack")
        for call, definition in (("adjust_vol(5)", "function adjust_vol"),
                                 ("adjust_vol(-5)", "function adjust_vol"),
                                 ("cycle_volume_options()", "function cycle_volume_options")):
            self.assertIn(call, code)
            self.assertIn(definition, soundpack)

    def test_every_help_command_is_handled(self):
        code = build.HELPERS.read_text(encoding="utf-8")
        help_block = code.split("inferno.helpText = [[", 1)[1].split("]]", 1)[0]
        commands = {line.split()[1] for line in help_block.splitlines()
                    if line.strip().startswith("mud ")}
        self.assertEqual(commands, {"help", "sounds", "test", "volume", "history", "speech",
                                    "lines", "review", "log", "interrupt", "subst",
                                    "background", "quiet", "music", "ambience",
                                    "update"})
        for cmd in commands:
            self.assertIn(f'cmd == "{cmd}"', code)

    def test_history_keys_and_help_match_history_commands(self):
        import re
        history = build.HISTORY.read_text(encoding="utf-8")
        code = build.HELPERS.read_text(encoding="utf-8")
        help_block = code.split("inferno.helpText = [[", 1)[1].split("]]", 1)[0]
        handled = set(re.findall(r'^\s*\[?"?(\w+)"?\]? = function', history, re.M))
        helped = set(re.findall(r"mud history (\w+)", help_block)) - {"N"}
        self.assertEqual(handled, helped)
        for name, _code, _mod, script in build.HISTORY_KEYS:
            word = re.search(r'"history (\w+)"', script).group(1)
            self.assertTrue(word in handled or 1 <= int(word) <= 10, word)
            # Each key is named in the help, so NVDA users can find it.
            key = name.split()[0]
            if not re.match(r"Alt\+\d$", key):
                self.assertIn(key, help_block, key)

    def test_mudlet_options_wired(self):
        import re
        code = build.HELPERS.read_text(encoding="utf-8")
        help_block = code.split("inferno.helpText = [[", 1)[1].split("]]", 1)[0]
        settings = "\n".join(self.help_topic(help_block, "settings"))
        table = code.split("inferno.mudletOptions = {", 1)[1].split("\n}", 1)[0]
        for name, setting, words in (("clear", "autoClearInputLine", ("on", "off")),
                                     ("echo", "showSentText", ("on", "off")),
                                     ("blanks", "blankLinesBehaviour", ("hide", "show"))):
            self.assertIn(f'cmd == "{name}"', code)
            block = table.split(f"  {name} = {{", 1)[1].split("\n  },", 1)[0]
            self.assertIn(f'setting = "{setting}"', block)
            self.assertEqual(set(re.findall(r"(\w+) = ", block.split("words = {", 1)[1]
                                            .split("}", 1)[0])), set(words))
            for word in words:
                self.assertIn(f"mud {name} {word}", settings)
            self.assertIn(f"mud {name} says which", settings.replace("\n", " ")
                          .replace("  ", " ").replace("  ", " "))
        self.assertIn("setConfig(opt.setting, value)", code)
        self.assertIn("getConfig(opt.setting)", code)

    def help_topic(self, help_block, topic):
        """Python copy of inferno.helpTopic in helpers.lua."""
        inside, lines = False, []
        for line in help_block.split("\n"):
            if line[:1].strip() and line.endswith(":"):
                heading = line[:-1].lower()
                inside = (heading.startswith(topic) or f"({topic}" in heading
                          or f" {topic}" in heading)
            elif line == "":
                inside = False
            if inside:
                lines.append(line)
        return lines

    def test_help_topics(self):
        code = build.HELPERS.read_text(encoding="utf-8")
        self.assertIn("function inferno.helpTopic", code)
        self.assertIn("inferno.helpTopic(rest)", code)
        help_block = code.split("inferno.helpText = [[", 1)[1].split("]]", 1)[0]
        for topic, expect in {
            "sounds": "mud sounds FOLDER",
            "volume": "mud volume up",
            "history": "mud history next",
            "channel": "mud history next",
            "lines": "mud lines N",
            "review": "mud review prev",
            "log": "mud log auto on",
            "speech": "tts on, tts off",
            "keys": "Shift+Enter",
            "aliases": "autotrack",
            "settings": "Sound folder",
        }.items():
            lines = self.help_topic(help_block, topic)
            self.assertTrue(lines, topic)
            self.assertIn(expect, "\n".join(lines), topic)
            self.assertTrue(lines[0].endswith(":"), topic)
        self.assertEqual(self.help_topic(help_block, "nothing"), [])
        # Every topic the help names is a real topic.
        intro = help_block.split("\n\n", 1)[0]
        for topic in ("sounds", "history", "lines", "review", "speech", "log", "keys",
                      "aliases", "settings"):
            self.assertIn(topic, intro)

    def test_recent_lines_wired(self):
        code = build.HELPERS.read_text(encoding="utf-8")
        lines = build.LINES.read_text(encoding="utf-8")
        help_block = code.split("inferno.helpText = [[", 1)[1].split("]]", 1)[0]
        self.assertIn("inferno.lines.command(rest)", code)
        for name in ("function l.command", "function l.get", "function l.recent"):
            self.assertIn(name, lines)
        for call in ("getLines(", "getLineCount()", "setClipboardText(", "appendCmdLine("):
            self.assertIn(call, lines)
        self.assertEqual(len(build.LINES_KEYS), 10)
        self.assertIn("Ctrl+1 to", help_block)
        self.assertIn("Ctrl+0", help_block)
        # No key is used twice across the whole package.
        combos = [(c, m) for _n, c, m, _s in build.KEYS]
        self.assertEqual(len(combos), len(set(combos)))

    def test_review_keys_and_help_match_review_commands(self):
        import re
        code = build.HELPERS.read_text(encoding="utf-8")
        lines = build.LINES.read_text(encoding="utf-8")
        help_block = code.split("inferno.helpText = [[", 1)[1].split("]]", 1)[0]
        self.assertIn("inferno.review.command(rest)", code)
        table = lines.split("r.commands = {", 1)[1].split("\n}", 1)[0]
        handled = set(re.findall(r"^\s*(\w+) = ", table, re.M))
        helped = set(re.findall(r"mud review (\w+)", help_block))
        self.assertEqual(handled, helped)
        self.assertEqual(len(build.REVIEW_KEYS), 9)
        for name, _code, _mod, script in build.REVIEW_KEYS:
            word = re.search(r'"review (\w+)"', script).group(1)
            self.assertIn(word, handled)
            key = name.split()[0]
            self.assertIn(key, help_block, key)
        for words in ("Ctrl+Shift+U", "Ctrl+Shift+Alt+S"):
            self.assertIn(words, help_block)

    def test_logging_wired(self):
        code = build.HELPERS.read_text(encoding="utf-8")
        help_block = code.split("inferno.helpText = [[", 1)[1].split("]]", 1)[0]
        self.assertIn("inferno.logCommand(rest)", code)
        for word in ("on", "off", "toggle", "auto on", "auto off", "auto"):
            self.assertIn(f'"{word}"', code)
        self.assertIn("startLogging(on)", code)
        # Starting by itself is a setting, off unless turned on.
        self.assertIn("if inferno.settings.autoLog and startLogging then", code)
        self.assertNotIn("autoLog = true", code)
        found = {(c, m): s for _n, c, m, s in build.KEYS}
        self.assertEqual(found[(ord("L"), 0x06000000)], 'inferno.command("log toggle")')
        for words in ("Ctrl+Shift+L", "mud log on", "mud log auto on", "mud log auto off"):
            self.assertIn(words, help_block)

    def test_interrupt_on_enter_wired(self):
        code = build.HELPERS.read_text(encoding="utf-8")
        help_block = code.split("inferno.helpText = [[", 1)[1].split("]]", 1)[0]
        self.assertIn("inferno.interruptCommand(rest)", code)
        self.assertIn('registerAnonymousEventHandler("sysDataSendRequest", "inferno.onSend")', code)
        self.assertIn("killAnonymousEventHandler(inferno.sendHandler)", code)
        # Off unless turned on: only "on" or "toggle" set it true.
        self.assertIn("if inferno.settings.interrupt then", code)
        self.assertNotIn("interrupt = true\n}", code)
        found = {(c, m): s for _n, c, m, s in build.KEYS}
        self.assertEqual(found[(build.KEY_RETURN, build.MOD_CTRL | build.MOD_ALT)],
                         'inferno.command("interrupt toggle")')
        for words in ("Ctrl+Alt+Enter", "mud interrupt on", "mud interrupt off"):
            self.assertIn(words, help_block)

    def test_shortcut_script_uses_launcher(self):
        script = (build.ROOT / "tools" / "make_shortcut.ps1").read_text(encoding="utf-8")
        # The launcher, not a versioned app-x.y.z folder, so updates don't break it.
        self.assertIn('"Mudlet_64_\\Mudlet.exe"', script)
        self.assertNotIn("app-", script)
        self.assertIn('"--profile=$MudletProfile"', script)
        readme = (build.ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("tools\\make_shortcut.ps1", readme)

    def test_substitutions_wired(self):
        code = build.HELPERS.read_text(encoding="utf-8")
        reader = build.READER.read_text(encoding="utf-8")
        help_block = code.split("inferno.helpText = [[", 1)[1].split("]]", 1)[0]
        self.assertIn("inferno.reader.command(rest)", code)
        self.assertIn("inferno.reader.noteLine(line)", code)
        self.assertIn("inferno.reader.sayMessage(text)", code)
        self.assertIn("inferno.reader.setSpeaking(wanted)", code)
        for word in ("on", "off", "add", "remove", "list", "clear"):
            self.assertIn(f'word == "{word}"', reader)
            self.assertIn(f"mud subst {word}" if word not in ("on", "off") else "mud subst on",
                          help_block)
        # Hidden lines aren't read; skips and changes are applied.
        self.assertIn("r.current.hidden = true", reader)
        self.assertIn('sub == "!skip"', reader)
        # Off unless turned on, and Mudlet's own reading is given back.
        self.assertIn("inferno.settings.subst.on == true", reader)
        self.assertIn('setConfig("announceIncomingText", s.mudletAnnounced ~= false)', reader)

    def test_missing_sounds_and_standins(self):
        import re
        code = build.HELPERS.read_text(encoding="utf-8")
        help_block = code.split("inferno.helpText = [[", 1)[1].split("]]", 1)[0]
        listing = self.script("sound list")
        self.assertIn("inferno.soundNames = {", listing)
        self.assertIn("[[steps.pipe.ogg]]", listing)
        # Names built at run time aren't listed as sounds.
        self.assertNotIn("howl.ogg", listing)
        self.assertNotIn("power.ogg]]", listing.replace("combat/power.ogg]]", ""))
        self.assertIn("inferno.missingCommand()", code)
        self.assertIn("inferno.standinsCommand(", code)
        self.assertIn("or inferno.standIn(file)", code)
        # Off unless turned on.
        self.assertIn("if not inferno.settings.standins", code)
        for words in ("mud sounds missing", "mud sounds standins on"):
            self.assertIn(words, help_block)
        # Every stand-in replaces a listed sound with a different one.
        table = code.split("inferno.standins = {", 1)[1].split("\n}", 1)[0]
        pairs = re.findall(r'\["([^"]+)"\] = "([^"]+)"', table)
        self.assertGreater(len(pairs), 10)
        for missing, instead in pairs:
            self.assertIn(f"[[{missing}]]", listing, missing)
            self.assertNotEqual(missing, instead)
        # In the project's sounds, stand-ins exist and the missing sounds don't.
        folder = build.SOUNDS
        if folder.exists():
            for missing, instead in pairs:
                self.assertFalse((folder / missing).exists(), missing)
                self.assertTrue((folder / instead).exists(), instead)

    def test_package_sounds_wired(self):
        code = build.HELPERS.read_text(encoding="utf-8")
        help_block = code.split("inferno.helpText = [[", 1)[1].split("]]", 1)[0]
        self.assertIn('"/InfernoMOO/sounds/"', code)
        # A set folder comes first, then the package's sounds, then the
        # sounds kept by the updater.
        update = code.split("function inferno.soundBase()", 1)[1].split("\nend", 1)[0]
        self.assertLess(update.index("settings.soundFolder"),
                        update.index("inferno.packageSounds"))
        self.assertLess(update.index("inferno.packageSounds"),
                        update.index("inferno.keptSounds"))
        self.assertIn('lower == "package" then', code)
        self.assertIn("inferno.usePackageSounds()", code)
        self.assertIn("mud sounds package", help_block)
        # "No folder" checks look at the sounds in use, not only the setting.
        self.assertNotIn('if inferno.settings.soundFolder == "" then', code)
        # The .mp3 copy plays when the soundpack asks for the .ogg, also for
        # stand-ins and the missing list; a folder of .ogg gets a warning.
        self.assertIn("function inferno.soundFile(file)", code)
        self.assertIn("file = inferno.soundFile(file) or inferno.standIn(file)", code)
        self.assertIn("return inferno.soundFile(path .. instead)", code)
        self.assertIn("if not inferno.soundFile(path .. name) then", code)
        self.assertNotIn("io.exists(path", code)
        self.assertEqual(code.count("inferno.warnOgg(folder)")
                         - code.count("function inferno.warnOgg(folder)"), 2)

    @unittest.skipUnless(importlib.util.find_spec("soundfile")
                         and (build.SOUNDS / "general" / "beep.ogg").exists(),
                         "needs soundfile and the project's sounds")
    def test_background_speech_wired(self):
        code = build.HELPERS.read_text(encoding="utf-8")
        bg = build.BACKGROUND.read_text(encoding="utf-8")
        reader = build.READER.read_text(encoding="utf-8")
        history = build.HISTORY.read_text(encoding="utf-8")
        help_block = code.split("inferno.helpText = [[", 1)[1].split("]]", 1)[0]
        # The command, and every word it takes, in help.
        self.assertIn("inferno.background.command(rest)", code)
        for word in ("off", "channels", "all"):
            self.assertIn(f"mud background {word}", help_block)
            self.assertIn(word, bg.split("b.modes = {", 1)[1].split("}", 1)[0])
        settings = "\n".join(self.help_topic(help_block, "settings"))
        self.assertIn("mud background", settings)
        self.assertIn("mud background", "\n".join(self.help_topic(help_block, "speech")))
        # Off unless turned on.
        self.assertIn('return "off"', bg.split("function b.mode()", 1)[1].split("\nend", 1)[0])
        # Lines, hidden lines and channel messages reach it.
        self.assertIn("inferno.background.noteLine(line)", code)
        self.assertIn("inferno.background.lineHidden()", reader)
        self.assertIn("inferno.background.channelMessage(category, message)", history)
        self.assertIn('category == "all"', bg)
        # The helper it starts comes with the package.
        self.assertIn('"/InfernoMOO/helper/speak.ps1"', bg)
        self.assertIn("SysWOW64", bg)
        self.assertTrue((build.HELPER / "speak.ps1").exists())
        self.assertTrue((build.HELPER / "nvdaControllerClient32.dll").exists())
        helper = (build.HELPER / "speak.ps1").read_text(encoding="utf-8")
        self.assertIn("nvdaControllerClient32.dll", helper)
        self.assertIn("FrontProcess() -eq $mudlet", helper)

    def test_quiet_lines_wired(self):
        code = build.HELPERS.read_text(encoding="utf-8")
        quiet = build.QUIET.read_text(encoding="utf-8")
        reader = build.READER.read_text(encoding="utf-8")
        help_block = code.split("inferno.helpText = [[", 1)[1].split("]]", 1)[0]
        self.assertIn("inferno.quiet.command(rest)", code)
        for word in ("on", "off", "open", "clear"):
            self.assertIn(f"mud quiet {word}", help_block)
            self.assertIn(f'"{word}"', quiet.split("function q.command(", 1)[1])
        self.assertIn("mud quiet on", "\n".join(self.help_topic(help_block, "settings")))
        # Off unless turned on.
        self.assertIn("inferno.settings.quiet == true", quiet)
        # New lines, sounds played and hidden lines all reach it.
        self.assertIn("inferno.quiet.noteLine(line)", code)
        play = code.split("function ppi.play(", 1)[1].split("\nend", 1)[0]
        self.assertIn("inferno.quiet.soundPlayed()", play)
        self.assertIn("inferno.quiet.lineHidden()", reader)
        # Only unmarked, new, non-blank lines are saved.
        flush = quiet.split("function q.flush()", 1)[1].split("\nend", 1)[0]
        for check in ("not entry.sounded", "not entry.hidden", 'text:find("%a")',
                      "not seen[text]"):
            self.assertIn(check, flush)
        self.assertIn('"/quiet_lines.txt"', quiet)

    def test_music_and_ambience_on_off_wired(self):
        code = build.HELPERS.read_text(encoding="utf-8")
        help_block = code.split("inferno.helpText = [[", 1)[1].split("]]", 1)[0]
        keys = {k.find("name").text: k.find("script").text
                for k in self.root.findall(".//KeyPackage//Key")}
        self.assertEqual(keys["Ctrl+Shift+M music on or off"], 'inferno.command("music toggle")')
        self.assertEqual(keys["Ctrl+Shift+A ambience on or off"],
                         'inferno.command("ambience toggle")')
        self.assertIn('inferno.loopCommand(cmd, rest)', code)
        for words in ("Ctrl+Shift+M", "Ctrl+Shift+A", "mud music stay on", "mud music stay off",
                      "mud ambience", "mud music toggle"):
            self.assertIn(words, help_block)
        settings = "\n".join(self.help_topic(help_block, "settings"))
        self.assertIn("mud music stay on", settings)
        self.assertIn("mud ambience stay on", settings)
        command = code.split("function inferno.loopCommand(", 1)[1].split("\nend", 1)[0]
        for word in ('"off"', '"on"', '"toggle"', '"stay"', '"stay on"', '"stay off"'):
            self.assertIn(word, command)
        # ss turns both off, remembering them.
        aliases = {a.find("name").text: a.find("script").text
                   for a in self.root.findall(".//AliasPackage//Alias")}
        self.assertEqual(aliases["ss"], "inferno.stopAllLoops()")
        # Ambience is told apart from music by its folder.
        self.assertIn('file:find("music/am/", 1, true)', code)
        # Off loops aren't started, by a new area or a volume change.
        play = code.split("function ppi.play(", 1)[1].split("\nend", 1)[0]
        self.assertIn("inferno.loopsOff[kind]", play)
        slide = code.split("function ppi.slideVol(", 1)[1].split("\nend", 1)[0]
        self.assertLess(slide.index("inferno.loopsOff[loop.kind]"), slide.index("startSound"))
        # Once off, they stay off in new areas and after a restart, unless
        # set to come back ("stay off"; v0.24).
        stays = code.split("function inferno.stays(", 1)[1].split("\nend", 1)[0]
        self.assertIn('inferno.settings[kind .. "Stays"] ~= false', stays)
        stop = code.split("function ppi.stop(", 1)[1].split("\nend", 1)[0]
        self.assertIn("if not inferno.stays(kind) then", stop)
        load = code.split("function inferno.loadSettings(", 1)[1].split("\nend", 1)[0]
        self.assertIn("inferno.stays(kind)", load)
        self.assertNotIn('settings[kind .. "Stays"] then', code)
        self.assertNotIn('settings[kind .. "Stays"] == true', code)

    @unittest.skipUnless(sys.platform == "win32", "needs Windows PowerShell")
    def test_helper_script_parses(self):
        import subprocess
        script = str(build.HELPER / "speak.ps1")
        check = ("$e = $null; [void][System.Management.Automation.Language.Parser]::"
                 f"ParseFile('{script}', [ref]$null, [ref]$e); $e.Count")
        out = subprocess.run(["powershell", "-NoProfile", "-Command", check],
                             capture_output=True, text=True, timeout=60)
        self.assertEqual(out.stdout.strip(), "0", out.stdout + out.stderr)

    def test_volume_zero_is_silent(self):
        code = build.HELPERS.read_text(encoding="utf-8")
        start = code.split("function inferno.startSound(", 1)[1].split("\nend", 1)[0]
        self.assertLess(start.index("if vol <= 0 then"), start.index("playSoundFile("))
        # Loops are remembered even when silent, so turning up restarts them.
        play = code.split("function ppi.play(", 1)[1].split("\nend", 1)[0]
        self.assertIn("inferno.loops[id] = { file = file, vol = vol, kind = kind }", play)
        slide = code.split("function ppi.slideVol(", 1)[1].split("\nend", 1)[0]
        self.assertIn("inferno.startSound(id, loop.file, true, loop.vol", slide)
        # Mudlet ignores key when stopping sounds, so each has its own tag.
        self.assertIn('tag = "inferno" .. id,', start)
        self.assertNotIn("stopSounds({ key", code)
        self.assertIn('stopSounds({ tag = "inferno" .. id })', slide)
        stop = code.split("function ppi.stop(", 1)[1].split("\nend", 1)[0]
        self.assertIn('stopSounds({ tag = "inferno" .. loopId })', stop)

    def test_build_with_sounds(self):
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            sounds = Path(tmp) / "Inferno"
            (sounds / "general").mkdir(parents=True)
            shutil.copy(build.SOUNDS / "general" / "beep.ogg",
                        sounds / "general" / "beep.ogg")
            (sounds / "general" / "chime.wav").write_bytes(b"RIFF")
            (sounds / "notes.txt").write_text("not a sound")
            out = build.build(Path(tmp) / "out", sounds=sounds)
            self.assertEqual(out.name, "InfernoMOO-with-sounds.mpackage")
            with zipfile.ZipFile(out) as z:
                # .ogg turned into .mp3 (Mudlet on Windows can't play .ogg);
                # other sounds kept as they are.
                self.assertEqual(sorted(z.namelist()),
                                 ["InfernoMOO.xml", "config.lua",
                                  "helper/nvdaControllerClient32.dll",
                                  "helper/speak.ps1",
                                  "sounds/even/general/beep.mp3",
                                  "sounds/even/general/chime.wav",
                                  "sounds/general/beep.mp3",
                                  "sounds/general/chime.wav",
                                  "sounds/sounds_version.txt"])
                self.assertEqual(z.read("sounds/sounds_version.txt").decode(),
                                 f"{build.SOUNDS_VERSION}\n")
                self.assertIn('mpackage = "InfernoMOO"',
                              z.read("config.lua").decode("utf-8"))
                info = z.getinfo("sounds/general/beep.mp3")
                self.assertEqual(info.compress_type, zipfile.ZIP_STORED)
                mp3 = z.read("sounds/general/beep.mp3")
                self.assertTrue(mp3[:3] == b"ID3" or mp3[0] == 0xFF)
            # Made once, kept for the next build.
            self.assertTrue((Path(tmp) / "out" / "mp3" / "sounds" / "general"
                             / "beep.mp3").exists())
            self.assertEqual(build.main(["--with-sounds", "--sounds",
                                         str(Path(tmp) / "nowhere")]), 1)

    @unittest.skipUnless(importlib.util.find_spec("soundfile")
                         and importlib.util.find_spec("numpy"), "needs soundfile")
    def test_even_volume_levels_sounds(self):
        import numpy as np
        import soundfile
        rate = 22050
        t = np.arange(rate) / rate
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "src"
            src.mkdir()
            # A very quiet tone and a loud one.
            for name, amp in (("quiet.wav", 0.003), ("loud.wav", 0.9)):
                soundfile.write(str(src / name), amp * np.sin(2 * np.pi * 440 * t), rate)
            levels = {}
            for name in ("quiet.wav", "loud.wav"):
                out, inside = build.even_copy(src / name, "sounds/" + name, Path(tmp) / "c")
                self.assertEqual(inside, "sounds/even/" + name)
                data, r = soundfile.read(str(out))
                levels[name] = build.loudness_db(data, r)
                self.assertLessEqual(build.peak_db(data), build.EVEN_PEAK_DB + 0.1)
            # Both end up near the target, within a dB or so.
            for name, level in levels.items():
                self.assertAlmostEqual(level, build.EVEN_TARGET_DB, delta=1.5, msg=name)

    def test_even_volume_setting_wired(self):
        code = build.HELPERS.read_text(encoding="utf-8")
        help_block = code.split("inferno.helpText = [[", 1)[1].split("]]", 1)[0]
        self.assertIn('inferno.evenCommand(lower:match("^even%s*(.-)%s*$"))', code)
        for words in ("mud sounds even on", "mud sounds even off"):
            self.assertIn(words, "\n".join(self.help_topic(help_block, "sounds")))
        self.assertIn("mud sounds even on", "\n".join(self.help_topic(help_block, "settings")))
        # Off unless turned on; uses the even/ copies only when they're there.
        update = code.split("function inferno.updatePath()", 1)[1].split("\nend", 1)[0]
        self.assertIn('inferno.settings.evenVolume and inferno.folderExists(base .. "even/")',
                      update)
        command = code.split("function inferno.evenCommand(", 1)[1].split("\nend\n", 1)[0]
        for word in ('"on"', '"off"', 'word == ""'):
            self.assertIn(word, command)
        # Playing music and ambience move to the other copies.
        self.assertIn("loop.file = moved", command)

    def test_extra_sounds(self):
        import re
        code = build.HELPERS.read_text(encoding="utf-8")
        table = code.split("inferno.builtStandins = {", 1)[1].split("\n}", 1)[0]
        pairs = re.findall(r'\["([^"]+)"\] = "([^"]+)"', table)
        self.assertGreaterEqual(len(pairs), 7)
        self.assertIn("or inferno.builtStandins[name]", code)
        listing = self.script("sound list")
        extra = build.SOUNDS / "extra"
        used = set(re.findall(r'"(extra/[^"]+)"', code))
        if build.SOUNDS.exists():
            for missing, instead in pairs:
                self.assertFalse((build.SOUNDS / missing).exists(), missing)
                self.assertTrue((build.SOUNDS / instead).exists(), instead)
                self.assertNotIn(f"[[{missing}]]", listing)
            # Every extra sound is used, short, and says where it came from.
            sources = (extra / "SOURCES.txt").read_text(encoding="utf-8")
            for f in extra.glob("*.ogg"):
                self.assertIn(f"extra/{f.name}", used, f.name)
                self.assertIn(f.name + ":", sources)
            # v0.25: Kenney sounds for switches and computer buttons.
            for name, instead in (("inv/switch.ogg", "extra/switch.ogg"),
                                  ("computer/button.ogg", "extra/computer_button.ogg")):
                self.assertIn(f'["{name}"] = "{instead}"', code)
        tool = (build.ROOT / "tools" / "prepare_extra.py").read_text(encoding="utf-8")
        for longest in re.findall(r'\.ogg"?,\s*([\d.]+),', tool):
            self.assertLessEqual(float(longest), 3.0)

    def test_sounds_zip(self):
        with tempfile.TemporaryDirectory() as tmp:
            sounds = Path(tmp) / "Inferno"
            (sounds / "general").mkdir(parents=True)
            (sounds / "general" / "chime.wav").write_bytes(b"RIFF")
            out = build.build_sounds_zip(sounds, Path(tmp) / "out")
            self.assertEqual(out.name, f"InfernoMOO-sounds-{build.SOUNDS_VERSION}.zip")
            with zipfile.ZipFile(out) as z:
                # Unpacked straight into the kept sounds folder.
                self.assertEqual(sorted(z.namelist()),
                                 ["even/general/chime.wav", "general/chime.wav",
                                  "sounds_version.txt"])

    def test_version_file(self):
        text = build.version_text()
        lines = dict(line.split("=", 1) for line in text.strip().split("\n"))
        self.assertEqual(lines["version"], build.VERSION)
        self.assertEqual(lines["sounds"], str(build.SOUNDS_VERSION))
        self.assertEqual(lines["soundsurl"],
                         f"https://github.com/{build.REPO}/releases/download/"
                         f"sounds-{build.SOUNDS_VERSION}/InfernoMOO-sounds-"
                         f"{build.SOUNDS_VERSION}.zip")

    def test_updater_wired(self):
        code = build.HELPERS.read_text(encoding="utf-8")
        update = build.UPDATE.read_text(encoding="utf-8")
        help_block = code.split("inferno.helpText = [[", 1)[1].split("]]", 1)[0]
        self.assertIn("inferno.update.command(rest)", code)
        keys = {k.find("name").text: k.find("script").text
                for k in self.root.findall(".//KeyPackage//Key")}
        self.assertEqual(keys["Ctrl+Shift+Alt+U check for updates"],
                         'inferno.command("update")')
        topic = "\n".join(self.help_topic(help_block, "update"))
        for words in ("mud update ", "mud update install", "mud update auto on",
                      "mud update auto off", "Ctrl+Shift+Alt+U"):
            self.assertIn(words, topic)
        self.assertIn("Ctrl+Shift+Alt+U", "\n".join(self.help_topic(help_block, "keys")))
        self.assertIn("mud update auto on", "\n".join(self.help_topic(help_block, "settings")))
        self.assertIn("update", help_block.split("\n\n", 1)[0])
        command = update.split("function u.command(", 1)[1].split("\nend", 1)[0]
        for word in ('"install"', '"auto"', '"auto on"', '"auto off"'):
            self.assertIn(word, command)
        # Looks where releases go, for the files a release has.
        self.assertIn(f'u.repo = "{build.REPO}"', update)
        self.assertIn('"/latest/download/version.txt"', update)
        self.assertIn('"/latest/download/InfernoMOO.mpackage"', update)
        for key in ("version", "sounds", "soundsurl"):
            self.assertIn(f"{key}=", build.version_text())
        self.assertIn("info.soundsurl", update)
        # Checking at start is off unless turned on, and never installs.
        startup = update.split("function u.startup()", 1)[1].split("\nend", 1)[0]
        self.assertIn("if inferno.settings.updateAuto then", startup)
        self.assertIn("u.check(true)", startup)
        self.assertNotIn("install", startup)
        # Reinstalling: stop what uses package files, keep the sounds, then
        # swap the package.
        reinstall = update.split("function u.reinstall(", 1)[1].split("\nend\n", 1)[0]
        order = ["stopSounds()", "inferno.background.stop()", "os.rename(",
                 'uninstallPackage("InfernoMOO")', "installPackage(package)"]
        positions = [reinstall.index(step) for step in order]
        self.assertEqual(positions, sorted(positions))
        self.assertEqual(build.PACKAGE, "InfernoMOO")
        # The kept sounds are used when the package's own aren't there.
        update_path = code.split("function inferno.soundBase()", 1)[1].split("\nend", 1)[0]
        self.assertLess(update_path.index("inferno.packageSounds"),
                        update_path.index("inferno.keptSounds"))
        self.assertIn('"/InfernoMOO-sounds/"', code)
        # A download is matched to its own file, and given up on in time.
        for name in ("sysDownloadDone", "sysDownloadError", "sysUnzipDone", "sysUnzipError"):
            self.assertIn(f'"{name}"', update)
        self.assertIn("tempTimer(seconds", update)

    def test_release_script(self):
        spec = importlib.util.spec_from_file_location(
            "release", build.ROOT / "tools" / "release.py")
        release = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(release)
        notes = release.changelog_notes("0.21")
        self.assertIn("Ctrl+Shift+M", notes)
        self.assertNotIn("NVDA checklist", notes)
        self.assertNotIn("## v0.20", notes)
        self.assertEqual(release.changelog_notes("9.99"), "Version 9.99.")
        # Publishing only with --publish.
        main = (build.ROOT / "tools" / "release.py").read_text(encoding="utf-8")
        self.assertIn('publish = "--publish" in args', main)
        self.assertLess(main.index("if not publish:"), main.index('"gh", "release", "create"'))

    def test_speech_toggle_wired(self):
        code = build.HELPERS.read_text(encoding="utf-8")
        help_block = code.split("inferno.helpText = [[", 1)[1].split("]]", 1)[0]
        aliases = {a.find("name").text: a for a in self.root.findall(".//AliasPackage//Alias")}
        import re
        tts = aliases["tts"]
        self.assertIn('inferno.command("speech " .. word)', tts.find("script").text)
        self.assertIn('word = "toggle"', tts.find("script").text)
        pattern = re.compile(tts.find("regex").text)
        self.assertEqual(pattern.match("tts").group(1), None)
        self.assertEqual(pattern.match("TTS off").group(1), "off")
        self.assertIsNone(pattern.match("ttsx"))
        for word in ("on", "off", "toggle", "status"):
            self.assertIn(f'word == "{word}"', code)
        self.assertIn('setConfig("announceIncomingText", wanted)', code)
        for words in ("mud speech toggle", "mud speech on", "tts on, tts off",
                      "tts status", "Ctrl+Shift+F12"):
            self.assertIn(words, help_block)

    def test_history_add_routed_from_execute(self):
        code = build.HELPERS.read_text(encoding="utf-8")
        self.assertIn("inferno.history.addCommand(command)", code)
        self.assertIn("function h.addCommand", build.HISTORY.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
