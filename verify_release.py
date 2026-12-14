"""Rebuild the nine experimental artifacts in an isolated source copy."""
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
COMMANDS = ["-m unittest -v", "check_cover.py", "check_examples.py",
            "run_experiments.py", "run_parallel.py", "small_stage.py", "run_fixed.py"]


def normalized(path):
    return path.read_bytes().replace(b"\r\n", b"\n")


def main():
    if sys.version_info < (3, 10):
        raise RuntimeError("Use Python 3.10 or newer")
    with TemporaryDirectory(prefix="fixed-roster-") as tmp:
        scratch = Path(tmp)
        for script in ROOT.glob("*.py"):
            shutil.copyfile(script, scratch / script.name)
        (scratch / "simulator").mkdir()
        for script in (ROOT / "simulator").glob("*.py"):
            shutil.copyfile(script, scratch / "simulator" / script.name)
        for command in COMMANDS:
            subprocess.run([sys.executable, *command.split()], cwd=scratch, check=True)
        expected = {f.name for f in (ROOT / "experiments").iterdir() if f.is_file()}
        rebuilt = {f.name for f in (scratch / "experiments").iterdir() if f.is_file()}
        if expected != rebuilt or len(expected) != 9:
            raise RuntimeError(f"Unexpected file list: {expected ^ rebuilt}")
        for name in sorted(expected):
            if normalized(ROOT / "experiments" / name) != normalized(scratch / "experiments" / name):
                raise RuntimeError(f"Content mismatch: {name}")
        print("All 9 artifacts match after newline normalization.")
    source = ROOT / "lean" / "ArknightsNP.lean"
    log = (source.parent / "verification.txt").read_text(encoding="utf-8-sig")
    variants = [source.read_bytes(), normalized(source)]
    if not any(hashlib.sha256(data).hexdigest().upper() in log for data in variants):
        raise RuntimeError("Lean source differs from recorded SHA256.")
    print("Lean source hash matches the recorded check. Lean was not rerun.")


if __name__ == "__main__":
    main()

