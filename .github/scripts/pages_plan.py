"""Plan a single Pages release against the last successfully published source."""

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SHARED = {
    ".github/pages-games.json",
    ".github/workflows/game-pages.yml",
    ".github/workflows/pages-bootstrap.yml",
}
STATE_REF = "refs/remotes/origin/pages-state"
MAIN_REF = "refs/remotes/origin/main"


def git(*args, check=True, **kwargs):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=check, **kwargs)


def ancestor(older, newer):
    result = git("merge-base", "--is-ancestor", older, newer, check=False)
    if result.returncode > 1:
        result.check_returncode()
    return result.returncode == 0


def read_catalog():
    games = json.loads((ROOT / ".github/pages-games.json").read_text())
    catalog = [entry[0] for entry in json.loads((ROOT / "gallery/games.json").read_text())]
    if len(games) != len(catalog) or set(games) != set(catalog):
        raise ValueError("Build recipes must match the Gallery catalog")
    for slug, recipe in games.items():
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
            raise ValueError(f"Invalid game slug: {slug}")
        if not isinstance(recipe.get("install"), str) or not isinstance(recipe.get("test"), bool):
            raise ValueError(f"Invalid build recipe: {slug}")
    return games


def select(games, paths, full=False):
    full = full or any(p in SHARED or p.startswith(".github/scripts/pages_") for p in paths)
    selected = [
        slug for slug in games
        if full or any(
            p.startswith(f"{slug}/")
            or p == f".github/workflows/{slug}.yml"
            or (slug == "inner-rail" and p.startswith("docs/plans/inner-rail/"))
            for p in paths
        )
    ]
    return full, selected, full or bool(selected) or any(p.startswith("gallery/") for p in paths)


def last_release():
    if git("show-ref", "--verify", "--quiet", STATE_REF, check=False).returncode:
        return None
    result = git("show", f"{STATE_REF}:source-sha", check=False, text=True)
    sha = result.stdout.strip()
    if result.returncode or not re.fullmatch(r"[0-9a-f]{40}", sha):
        return None
    return sha if git("cat-file", "-e", f"{sha}^{{commit}}", check=False).returncode == 0 else None


def plan(games, head, manual):
    if not ancestor(head, MAIN_REF):
        print("Skipping a commit no longer on main.", file=sys.stderr)
        return False, [], False
    last = last_release()
    if last and ancestor(head, last) and (head != last or not manual):
        print("Skipping an already published or superseded commit.", file=sys.stderr)
        return False, [], False
    if manual or not last or not ancestor(last, head):
        return select(games, [], full=True)
    changed = git("diff", "--no-renames", "--name-only", "-z", last, head).stdout
    return select(games, [p.decode("utf-8", "surrogateescape") for p in changed.split(b"\0") if p])


if __name__ == "__main__":
    games = read_catalog()
    full, selected, publish = plan(games, sys.argv[1], sys.argv[2] == "workflow_dispatch")
    snapshot = git("rev-parse", "--verify", STATE_REF, check=False, text=True)
    print(f"snapshot={snapshot.stdout.strip()}")
    print(f"full={str(full).lower()}")
    print(f"publish={str(publish).lower()}")
    print(f"games={json.dumps(selected)}")
