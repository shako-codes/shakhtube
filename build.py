
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent

commands = [
    sys.executable,
    "-m",
    "PyInstaller",
    "--noconfirm",
    "--clean",
    "--windowed",
    "--onedir",
    "--name",
    "ShakhTube",
    "--osx-bundle-identifier",
    "ge.shako.shakhtube",
    "--add-data",
    f"{ROOT / 'assets'}:assets",
    str(ROOT / "src" / "main.py"),
]

subprocess.run(commands, check=True)

print("\nBuild completed.")
print("Application: dist/ShakhTube.app")
