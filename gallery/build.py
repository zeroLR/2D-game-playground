"""Build the shared Pages gallery and synchronize the README games table."""
import argparse
import json
import shutil
from html import escape
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
GAMES = json.loads((HERE / "games.json").read_text())
BASE = "https://blog.zerolr.net/2D-game-playground/"
START = "<!-- games:start -->"
END = "<!-- games:end -->"


def sync_readme(write):
    path = ROOT / "README.md"
    original = path.read_text()
    before, rest = original.split(START)
    _, after = rest.split(END)
    rows = ["| Game | Source | Play |", "|---|---|---|"]
    for slug, title, _, _ in GAMES:
        rows.append(f"| {title} | [`{slug}/`](./{slug}/) | [Play]({BASE}{slug}/) |")
    updated = before + START + "\n" + "\n".join(rows) + "\n" + END + after
    if write:
        path.write_text(updated)
    elif updated != original:
        raise SystemExit("Run python3 gallery/build.py --readme")


def build(site):
    cards = []
    tags = sorted({tag for _, _, labels, _ in GAMES for tag in labels})
    filters = ['<button type="button" data-tag="" aria-pressed="true">全部</button>']
    for tag in tags:
        filters.append(f'<button type="button" data-tag="{escape(tag)}" aria-pressed="false">{escape(tag)}</button>')
    for slug, title, labels, description in GAMES:
        if not (site / slug / "index.html").is_file():
            raise SystemExit(f"Missing published game: {slug}")
        filename = f"{slug}.webp"
        target = site / "gallery" / "shots" / filename
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(HERE / "shots" / filename, target)
        badges = "".join(f"<small>{escape(tag)}</small>" for tag in labels)
        cards.append(f"""<details data-tags="{' '.join(labels)}"><summary>
        <span class="screen"><img src="./gallery/shots/{filename}" alt="{escape(title)} 遊戲畫面" loading="lazy"></span>
        <span class="caption"><span class="tags">{badges}</span><strong>{escape(title)}</strong><span class="toggle" aria-hidden="true"></span></span>
        </summary><div class="info"><p>{escape(description)}</p><a href="./{slug}/" aria-label="遊玩 {escape(title)}">開始遊玩 ↗</a></div></details>""")
    template = (HERE / "index.html").read_text()
    featured = next((game for game in GAMES if game[0] == "stack-shift"), GAMES[0])
    slug, title, labels, _ = featured
    values = {
        "feature-slug": slug,
        "feature-title": escape(title),
        "feature-tags": " · ".join(map(escape, labels)),
        "count": str(len(GAMES)),
        "filters": "".join(filters),
        "cards": "\n".join(cards),
    }
    for key, value in values.items():
        template = template.replace(f"<!-- {key} -->", value)
    (site / "index.html").write_text(template)


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--site", type=Path)
parser.add_argument("--readme", action="store_true")
args = parser.parse_args()
slugs = [game[0] for game in GAMES]
projects = {p.parent.name for p in ROOT.glob("*/package.json") if (p.parent / "index.html").is_file()}
if set(slugs) != projects or len(slugs) != len(projects):
    raise SystemExit("Gallery catalog and game directories differ")
sync_readme(args.readme)
if args.site:
    build(args.site)
