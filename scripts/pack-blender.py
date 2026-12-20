"""Refresh the image CLI shipped inside standalone Blender installs. No network."""
import argparse
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / "skills"
SOURCE = SKILLS / "generate-image" / "scripts"
DEST = SKILLS / "blender" / "scripts" / "image"
# Only the CLI and its local imports. Never package runtime caches or settings.
FILES = ("generate.py", "doctor.py", "imagegen_core.py", "backends.py", "keychain.py")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    if not check:
        DEST.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        data = (SOURCE / name).read_bytes()
        target = DEST / name
        if check:
            if not target.is_file() or target.read_bytes() != data:
                raise SystemExit(f"Stale {target}. Run python3 scripts/pack-blender.py")
        else:
            target.write_bytes(data)


if __name__ == "__main__":
    main()
