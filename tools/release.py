"""Publish a release on GitHub, for "mud update" to find.

Usage:  py tools/release.py            show what it would do (changes nothing)
        py tools/release.py --publish  build and publish the release

Publishing makes release vVERSION (VERSION from converter/build.py) with
InfernoMOO.mpackage and version.txt. If no release has this sounds version
yet (SOUNDS_VERSION in build.py), it first makes release sounds-N with the
sounds zip; later releases share it. Needs the GitHub command gh, signed in.

Before publishing it runs all the tests, and stops if anything isn't
committed and pushed, or the release already exists.
"""

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "converter"))
import build  # noqa: E402


def run(cmd, check=True):
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=check)


def release_exists(tag):
    return run(["gh", "release", "view", tag, "--repo", build.REPO], check=False).returncode == 0


def changelog_notes(version):
    """The changelog's section for this version, for the release notes."""
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    match = re.search(rf"^## v{re.escape(version)}\b.*?$(.*?)(?=^## v|\Z)", text,
                      re.MULTILINE | re.DOTALL)
    notes = match.group(1).strip() if match else ""
    # The NVDA checklist is for testing, not for players.
    notes = notes.split("### NVDA checklist", 1)[0].strip()
    return notes or f"Version {version}."


def problems():
    """Reasons not to publish, as a list of sentences."""
    found = []
    tests = run([sys.executable, "-m", "unittest", "discover", "-s", "converter/tests"],
                check=False)
    if tests.returncode != 0:
        found.append("The tests fail. Run: py -m unittest discover -s converter/tests")
    if run(["git", "status", "--porcelain"]).stdout.strip():
        found.append("There are changes not committed.")
    run(["git", "fetch", "--quiet", "origin"], check=False)
    ahead = run(["git", "rev-list", "--count", "origin/main..HEAD"], check=False)
    if ahead.returncode != 0 or ahead.stdout.strip() != "0":
        found.append("There are commits not pushed to GitHub.")
    if release_exists(f"v{build.VERSION}"):
        found.append(f"Release v{build.VERSION} is already published. "
                     "Count VERSION up in converter/build.py first.")
    return found


def main(args):
    publish = "--publish" in args
    tag = f"v{build.VERSION}"
    sounds_tag = build.sounds_tag()
    need_sounds = not release_exists(sounds_tag)

    print(f"Release {tag}: InfernoMOO.mpackage and version.txt.")
    if need_sounds:
        print(f"First, release {sounds_tag} with {build.sounds_zip_name()} "
              "(no release has these sounds yet).")
    else:
        print(f"Sounds: release {sounds_tag} already has them.")

    found = problems()
    for problem in found:
        print("Stop: " + problem)
    if found:
        return 1
    if not publish:
        print("Nothing published. To publish, run: py tools/release.py --publish")
        return 0

    package = build.build()
    version_file = build.BUILD / "version.txt"
    version_file.write_text(build.version_text(), encoding="utf-8", newline="\n")
    head = run(["git", "rev-parse", "HEAD"]).stdout.strip()

    if need_sounds:
        if not build.SOUNDS.is_dir():
            print(f"Sound folder not found: {build.SOUNDS}")
            return 1
        print("Building the sounds zip (this takes a while the first time).")
        sounds_zip = build.build_sounds_zip(build.SOUNDS)
        run(["gh", "release", "create", sounds_tag, str(sounds_zip), "--repo", build.REPO,
             "--target", head, "--latest=false",
             "--title", f"Sounds {build.SOUNDS_VERSION}",
             "--notes", "The soundpack's sounds, for mud update install."])
        print(f"Published {sounds_tag}.")

    run(["gh", "release", "create", tag, str(package), str(version_file),
         "--repo", build.REPO, "--target", head, "--latest",
         "--title", f"InfernoMOO soundpack {build.VERSION}",
         "--notes", changelog_notes(build.VERSION)])
    print(f"Published {tag}: https://github.com/{build.REPO}/releases/tag/{tag}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except subprocess.CalledProcessError as e:
        print("Failed: " + " ".join(e.cmd))
        print(e.stderr)
        sys.exit(1)
