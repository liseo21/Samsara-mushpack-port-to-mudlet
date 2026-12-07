"""Make the extra sounds in sounds/extra from downloaded or existing sounds.

Usage:  py tools/prepare_extra.py

Each sound has its silence trimmed off both ends, is cut to at most a few
seconds (fading out), and is levelled to the middle loudness of the
soundpack, so it fits in with the rest. The downloads are in
"new sounds/downloads" (not kept in git); SOURCES.txt says where each came
from. The soundpack plays these as stand-ins for missing sounds.
"""

import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "converter"))
import build  # noqa: E402

DOWNLOADS = ROOT / "new sounds" / "downloads"
EXTRA = build.SOUNDS / "extra"
BSB = "https://bigsoundbank.com/"

# (new name, source file, longest in seconds, where it came from)
SOURCES = [
    ("ooc.ogg", DOWNLOADS / "bigsoundbank" / "ooc-2059.ogg", 1.5,
     BSB + "notification-lasomarie-1-s2059.html"),
    ("swing.ogg", DOWNLOADS / "bigsoundbank" / "swing4-0128.ogg", 1.5,
     BSB + "sword-through-the-air-s0128.html"),
    ("flail.ogg", DOWNLOADS / "bigsoundbank" / "flail-1797.ogg", 1.5,
     BSB + "whoosh-5-s1797.html"),
    ("whoosh.ogg", DOWNLOADS / "bigsoundbank" / "whoosh-1795.ogg", 1.5,
     BSB + "whoosh-3-s1795.html"),
    ("alarm.ogg", DOWNLOADS / "bigsoundbank" / "camflash-1586.ogg", 2.0,
     BSB + "buzzer-4-s1586.html"),
    ("weapon_ready.ogg", DOWNLOADS / "bigsoundbank" / "npcattack1-1985.ogg", 1.5,
     BSB + "pistol-cocking-2-s1985.html"),
    ("robot_fall.ogg", DOWNLOADS / "bigsoundbank" / "robofall-1772.ogg", 2.5,
     BSB + "falling-sheet-steel-bar-2-s1772.html"),
    ("connected.ogg", DOWNLOADS / "bigsoundbank" / "charcheck-1631.ogg", 2.0,
     BSB + "microwave-bell-s1631.html"),
    ("payment.ogg", DOWNLOADS / "bigsoundbank" / "transfer-3527.ogg", 1.0,
     BSB + "beep-of-a-cash-register-2-s3527.html"),
    ("acid.ogg", DOWNLOADS / "bigsoundbank" / "acid-2497.ogg", 2.5,
     BSB + "man-vomiting-2-s2497.html"),
    ("creature_power.ogg", DOWNLOADS / "bigsoundbank" / "creaturepower-2111.ogg", 2.5,
     BSB + "zombie-6-s2111.html"),
    ("cackle.ogg", DOWNLOADS / "bigsoundbank" / "cackle-2097.ogg", 3.0,
     BSB + "delirious-laughter-7-s2097.html"),
    ("shrapnel.ogg", build.SOUNDS / "combat" / "gore - flesh and bone crunch wet - hard - 4.ogg",
     2.0, "the soundpack's own combat/gore - flesh and bone crunch wet - hard - 4.ogg"),
]

FADE_SECONDS = 0.15
SILENCE_BELOW_PEAK_DB = 55


def trim(data, rate, longest):
    """Cut silence off both ends, then cut to longest seconds, fading out."""
    mono = np.abs(data.mean(axis=1) if data.ndim > 1 else data)
    floor = mono.max() * 10 ** (-SILENCE_BELOW_PEAK_DB / 20) if mono.size else 0
    loud = np.nonzero(mono > floor)[0]
    if loud.size:
        data = data[loud[0]: loud[-1] + 1]
    most = int(rate * longest)
    if len(data) > most:
        data = data[:most].copy()
        fade = min(int(rate * FADE_SECONDS), most)
        ramp = np.linspace(1.0, 0.0, fade)
        data[-fade:] *= ramp[:, None] if data.ndim > 1 else ramp
    return data


def main():
    soundfile = build._soundfile()
    EXTRA.mkdir(parents=True, exist_ok=True)
    lines = ["Extra sounds for the InfernoMOO soundpack, played as stand-ins for",
             "missing sounds. Made by tools/prepare_extra.py (trimmed, shortened,",
             "levelled). BigSoundBank sounds are CC0 (public domain).", ""]
    for name, source, longest, origin in SOURCES:
        if not source.exists():
            print(f"Missing download: {source}")
            return 1
        data, rate = soundfile.read(str(source))
        data = trim(data, rate, longest)
        data = data * 10 ** (build.even_gain_db(data, rate) / 20)
        soundfile.write(str(EXTRA / name), data, rate, format="OGG", subtype="VORBIS")
        print(f"{name}: {len(data) / rate:.1f} s, from {origin}")
        lines.append(f"{name}: {origin}")
    (EXTRA / "SOURCES.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
