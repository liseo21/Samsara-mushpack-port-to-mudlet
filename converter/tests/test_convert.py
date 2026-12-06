import re
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import convert  # noqa: E402
from convert import Trigger  # noqa: E402


def trig(**kw):
    base = dict(match="x", regexp=False, ignore_case=False, enabled=True,
                sequence=100, order=0, group="", send_to="12", send="",
                omit=False, keep_evaluating=False)
    base.update(kw)
    return Trigger(**base)


class WildcardTests(unittest.TestCase):
    def test_star_becomes_group_and_whole_line(self):
        self.assertEqual(convert.wildcard_to_regex("You start climbing towards *"),
                         "^You start climbing towards (.*?)$")

    def test_regex_characters_are_escaped(self):
        regex = convert.wildcard_to_regex("[ ERROR *] (ok?) 5.")
        self.assertEqual(regex, r"^\[ ERROR (.*?)\] \(ok\?\) 5\.$")
        m = re.match(regex, "[ ERROR disk full] (ok?) 5.")
        self.assertEqual(m.group(1), "disk full")

    def test_regex_triggers_kept_and_ignore_case(self):
        self.assertEqual(convert.trigger_regex(trig(match="^a(b)$", regexp=True)), "^a(b)$")
        self.assertEqual(convert.trigger_regex(trig(match="hi", ignore_case=True)), "(?i)^hi$")


class ReplaceWildcardTests(unittest.TestCase):
    def test_wildcard_inside_string(self):
        self.assertEqual(convert.replace_wildcards('ppi.play(path.."mutations/%1.ogg",0,0,Gv)'),
                         'ppi.play(path..("mutations/" .. (matches[2] or "") .. ".ogg"),0,0,Gv)')

    def test_whole_line_and_several(self):
        self.assertEqual(convert.replace_wildcards('print("%0")'), 'print((matches[1] or ""))')
        self.assertEqual(convert.replace_wildcards("x='%1=%2'"),
                         "x=((matches[2] or \"\") .. '=' .. (matches[3] or \"\"))")

    def test_strings_without_wildcards_and_comments_untouched(self):
        code = 'a = "100% sure" -- uses %1\nb = "say \\"%x\\""'
        self.assertEqual(convert.replace_wildcards(code), code)


class PathTests(unittest.TestCase):
    def test_mushclient_folder_becomes_path(self):
        self.assertEqual(convert.fix_paths('GetInfo("56").."worlds/inferno/combat/a.ogg"'),
                         'path .. "combat/a.ogg"')
        self.assertEqual(convert.fix_paths('GetInfo("56").."/worlds/npcs/x.ogg"'),
                         'path .. "npcs/x.ogg"')


class TriggerScriptTests(unittest.TestCase):
    def test_claim_first_then_code(self):
        s = convert.trigger_script(trig(send='ppi.play(path.."a.ogg",0,0,Gv)'))
        self.assertEqual(s.splitlines(), ["if not inferno.claim(false) then return end",
                                          'ppi.play(path.."a.ogg",0,0,Gv)'])

    def test_keep_evaluating(self):
        self.assertIn("inferno.claim(true)", convert.trigger_script(trig(keep_evaluating=True)))

    def test_omit_after_script_or_before_for_send_to_14(self):
        after = convert.trigger_script(trig(send="x()", omit=True, send_to="12")).splitlines()
        self.assertEqual(after[1:], ["x()", "deleteLine()"])
        before = convert.trigger_script(trig(send="x()", omit=True, send_to="14")).splitlines()
        self.assertEqual(before[1:], ["deleteLine()", "x()"])

    def test_empty_trigger_still_claims_line(self):
        self.assertEqual(convert.trigger_script(trig(send_to="0")),
                         "if not inferno.claim(false) then return end")

    def test_send_to_world_sends_each_line(self):
        s = convert.trigger_script(trig(send="@gender", send_to="0"))
        self.assertIn('send("@gender")', s)


class ScriptCodeTests(unittest.TestCase):
    def test_bare_wildcard_runs_through_inferno_run(self):
        self.assertEqual(convert.script_code("area=%1"), "inferno.run([[area=%1]])")
        self.assertEqual(convert.script_code("print(%1)"), "inferno.run([[print(%1)]])")

    def test_wildcard_in_string_stays_static(self):
        self.assertEqual(convert.script_code('craft="%1"'), 'craft=(matches[2] or "")')

    def test_world_sends_with_wildcards_and_quotes(self):
        self.assertEqual(convert.world_sends("prep %1 on sew"),
                         ['send(("prep " .. (matches[2] or "") .. " on sew"))'])
        self.assertEqual(convert.world_sends('say "hi" \\o/\n\nwave'),
                         ['send("say \\"hi\\" \\\\o/")', 'send("wave")'])


class SoundNameTests(unittest.TestCase):
    def test_sound_names(self):
        text = ('ppi.play(path.."steps/walk.ogg",0,0,Gv) '
                'ppi.play(GetInfo("56").."worlds/inferno/combat/hit.ogg",0,0,Gv) '
                'ppi.play(path.."npcs/"..gender.."/howl.ogg",0,0,Gv) '
                'ppi.play(path.."npcs/%2/power.ogg",0,0,Gv) '
                'ppi.play(path.."steps/walk.ogg",0,0,Gv)')
        self.assertEqual(convert.sound_names(text), ["combat/hit.ogg", "steps/walk.ogg"])


class AliasAndKeypadTests(unittest.TestCase):
    def setUp(self):
        here = Path(__file__).resolve().parents[2] / "mushclient"
        self.plugin = convert.read_plugin(here / "inferno_moo.xml")
        self.world = convert.read_world(here / "Inferno.MCL")

    def test_aliases(self):
        aliases = {a.match: a for a in convert.read_aliases(self.plugin)}
        self.assertEqual(len(aliases), 14)
        self.assertNotIn("InfernoMOO:help", aliases)
        self.assertEqual(convert.alias_regex(aliases["sew *"]), "^sew (.*?)$")
        self.assertEqual(convert.alias_regex(aliases["ss"]), "^ss$")
        self.assertEqual(convert.alias_regex(aliases["^autotrack"]), "^autotrack")
        self.assertEqual(convert.alias_script(aliases["^autotrack"]), "toggle_autotrack()")
        self.assertEqual(convert.alias_script(aliases["fish *"]),
                         'send(("cast pole to " .. (matches[2] or "")))')

    def test_keypad(self):
        keys = dict(convert.read_keypad(self.world))
        self.assertEqual(len(keys), 15)
        self.assertEqual(keys["8"], "north")
        self.assertEqual(keys["5"], "WHO")
        self.assertEqual(keys["+"], "down")


class SourceTests(unittest.TestCase):
    def setUp(self):
        self.root = convert.read_plugin(Path(__file__).resolve().parents[2] / "mushclient" / "inferno_moo.xml")

    def test_reads_all_triggers_in_mushclient_order(self):
        triggers = convert.read_triggers(self.root)
        self.assertEqual(len(triggers), 560)
        keys = [(t.sequence, t.order) for t in triggers]
        self.assertEqual(keys, sorted(keys))
        self.assertEqual(triggers[0].sequence, 25)

    def test_no_mushclient_wildcards_left(self):
        for t in convert.read_triggers(self.root):
            self.assertNotRegex(convert.trigger_script(t), r'"[^"\n]*%\d[^"\n]*"', t.match)

    def test_long_string_safe(self):
        self.assertEqual(convert.lua_long_string("a]]b"), "[=[a]]b]=]")


if __name__ == "__main__":
    unittest.main()
