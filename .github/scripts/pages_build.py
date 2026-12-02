"""Run the committed build recipe without evaluating it as shell code."""

import json
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def main(game):
    recipe = json.loads((ROOT / ".github/pages-games.json").read_text())[game]
    cwd = ROOT / game
    subprocess.run(shlex.split(recipe["install"]), cwd=cwd, check=True)
    if recipe["test"]:
        subprocess.run(["npm", "test"], cwd=cwd, check=True)
    subprocess.run(["npm", "run", "build"], cwd=cwd, check=True)


if __name__ == "__main__":
    main(sys.argv[1])
