"""Local project runner. Run only projects you trust. Scene files are Python code."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
CONFIG = Path.home() / ".config" / "explainer-video" / "preferences.json"
OPTIONS = {
    "music": {"soft": "1", "quiet": "0.4", "off": "0"},
    "voice": {"af_heart": "af_heart", "am_michael": "am_michael"},
    "pace": {"relaxed": "0.86", "normal": "1", "brisk": "1.12"},
    "captions": {"on": "on", "off": "off"},
}


def preferences(edit=False):
    current = json.loads(CONFIG.read_text()) if CONFIG.exists() else {}
    for key, choices in OPTIONS.items():
        default = current.get(key, next(iter(choices)))
        if default not in choices:
            default = next(iter(choices))
        if edit:
            while True:
                value = input(f"{key} ({'/'.join(choices)}) [{default}]: ").strip() or default
                if value in choices:
                    default = value
                    break
        current[key] = default
    if edit:
        CONFIG.parent.mkdir(parents=True, exist_ok=True)
        CONFIG.write_text(json.dumps(current, indent=2) + "\n")
        print("Saved", CONFIG)
    return {key.upper(): choices[current[key]] for key, choices in OPTIONS.items()}


def scaffold(folder):
    if folder.exists():
        sys.exit(f"Choose a new directory. Already exists: {folder}")
    folder.mkdir(parents=True)
    for source in (ROOT / "template").glob("*.py"):
        shutil.copyfile(source, folder / source.name)


def render(folder, env, preview=False):
    def run(*args):
        subprocess.run([sys.executable, *args], cwd=folder, env={**os.environ, **env}, check=True)
    run("prep_data.py")
    run("tts.py")
    run("render.py", "sheet")
    if not preview:
        run("render.py", "video")
        run("mux.py")


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("settings", "demo", "new", "preview", "render"):
        command = commands.add_parser(name)
        if name in ("new", "preview", "render"):
            command.add_argument("folder", type=Path)
        if name in ("demo", "preview", "render"):
            for key, choices in OPTIONS.items():
                command.add_argument("--" + key, choices=list(choices))
    args = parser.parse_args()
    if args.command == "new":
        scaffold(args.folder)
        print("Edit prep_data.py, narration.py and scenes.py in", args.folder)
        return
    if args.command == "settings":
        preferences(True)
        return
    if not CONFIG.exists() and sys.stdin.isatty():
        answer = input("Keep soft music, Heart voice, relaxed pace and captions? [Y/n] ")
        if answer.strip().lower() not in ("n", "no"):
            CONFIG.parent.mkdir(parents=True, exist_ok=True)
            CONFIG.write_text("{}\n")
        else:
            preferences(True)
    env = preferences()
    for key, choices in OPTIONS.items():
        if value := getattr(args, key):
            env[key.upper()] = choices[value]
    if args.command == "demo":
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "sample"
            scaffold(folder)
            render(folder, env)
            dest = ROOT / "demo"
            dest.mkdir(exist_ok=True)
            for name in ("waiting-time.mp4", "waiting-time.srt", "build/sheet.png"):
                shutil.copy(folder / name, dest)
            print("Watch", dest / "waiting-time.mp4")
    else:
        render(args.folder.resolve(), env, args.command == "preview")


if __name__ == "__main__":
    main()
