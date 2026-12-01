# 2D-game-playground

A folder of small browser games, each in its own subfolder.

## Games

[Open the Game Gallery](https://blog.zerolr.net/2D-game-playground/)

<!-- games:start -->
| Game | Source | Play |
|---|---|---|
| Rune Ball | [`rune-ball/`](./rune-ball/) | [Play](https://blog.zerolr.net/2D-game-playground/rune-ball/) |
| 書頁迷城 | [`paper-trails/`](./paper-trails/) | [Play](https://blog.zerolr.net/2D-game-playground/paper-trails/) |
| Inner Rail | [`inner-rail/`](./inner-rail/) | [Play](https://blog.zerolr.net/2D-game-playground/inner-rail/) |
| Iron Tempest | [`iron-tempest/`](./iron-tempest/) | [Play](https://blog.zerolr.net/2D-game-playground/iron-tempest/) |
| Domino Mischief | [`domino-mischief/`](./domino-mischief/) | [Play](https://blog.zerolr.net/2D-game-playground/domino-mischief/) |
| Axiom | [`axiom/`](./axiom/) | [Play](https://blog.zerolr.net/2D-game-playground/axiom/) |
| Bitland | [`bitland/`](./bitland/) | [Play](https://blog.zerolr.net/2D-game-playground/bitland/) |
| Gomoku RPG | [`gomoku-rpg/`](./gomoku-rpg/) | [Play](https://blog.zerolr.net/2D-game-playground/gomoku-rpg/) |
| Inkbound | [`inkbound/`](./inkbound/) | [Play](https://blog.zerolr.net/2D-game-playground/inkbound/) |
| Neon Siege | [`neon-siege/`](./neon-siege/) | [Play](https://blog.zerolr.net/2D-game-playground/neon-siege/) |
| Stack Shift | [`stack-shift/`](./stack-shift/) | [Play](https://blog.zerolr.net/2D-game-playground/stack-shift/) |
| Vertex Parkour | [`vertex-parkour/`](./vertex-parkour/) | [Play](https://blog.zerolr.net/2D-game-playground/vertex-parkour/) |
| Simple Roguelike | [`simple-roguelike/`](./simple-roguelike/) | [Play](https://blog.zerolr.net/2D-game-playground/simple-roguelike/) |
<!-- games:end -->

## Development

Each game is an independent Vite project. For example:

```sh
cd bitland
npm install
npm run dev
npm test
npm run build
```

## Deployment

GitHub Pages is published through per-game workflows that call the reusable [`.github/workflows/game-pages.yml`](./.github/workflows/game-pages.yml), with [`.github/workflows/pages-bootstrap.yml`](./.github/workflows/pages-bootstrap.yml) providing the full-site recovery/bootstrap path.

Each game is served under `https://blog.zerolr.net/2D-game-playground/<game-folder>/`.

## Agent skills

`.agent/skills/` and `.claude/skills/` contain project development references used by coding agents.
