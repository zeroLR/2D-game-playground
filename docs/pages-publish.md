# Game Gallery Pages publishing

## Why there is one publisher

After PR #407, the full-site build and several per-game deployment jobs shared
the `pages-publish` concurrency group. The game builds passed, but pending
publishes were cancelled. `cancel-in-progress: false` protected the running job,
not the default one-slot pending queue. See the [successful full-site run](https://github.com/zeroLR/2D-game-playground/actions/runs/46695268827)
and [a cancelled incremental publish](https://github.com/zeroLR/2D-game-playground/actions/runs/46695269337).

`pages-bootstrap.yml` is now the sole publisher. Individual game PR and manual
CI workflows retain their existing job names but do not publish. A relevant push
to `main` has one planner, a parallel build job per selected game, and one
publisher. Gallery-only changes can publish without rebuilding games; unrelated
changes have no deploy job. Build failures prevent the whole release.

## Incremental and recovery modes

- The publisher overlays game artifacts onto the last complete `pages-state`
  snapshot and rebuilds the gallery. It advances the snapshot and its
  `source-sha` only after Pages reports success. The next run compares against
  that SHA, so changes from a failed or cancelled run are not lost.
- The first release after migration, a missing source marker, changed build
  recipes/shared release code, or a manual run on `main` builds the full catalog
  and replaces the site rather than overlaying it. Removed games do not linger
  after a full rebuild.
- Releases use one queue. An older run cannot replace an already published
  descendant revision. If a failed-job-only retry reports that Pages state
  changed after planning, rerun **all jobs** to replan or use the latest
  `main` release.
- For recovery, select **Actions → Game Gallery Pages → Run workflow → main**.
  Dispatch the Pages workflow, not a game's CI workflow.

## Verification

Run:

```sh
python3 -m unittest discover -s .github/scripts -p 'pages_test*.py' -v
python3 gallery/build.py
```

After the first deployment, open the Gallery and two changed games under
`/2D-game-playground/`; confirm the game entry points and JS/CSS load from the
game's subpath. In Actions, check that a multi-game push has one successful
`publish` job, and a Gallery-only push skips the build matrix. A PR must never
run `publish`.
