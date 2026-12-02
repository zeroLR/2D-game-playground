import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pages_plan as release


class SelectionTests(unittest.TestCase):
    def setUp(self):
        self.games = release.read_catalog()

    def test_single_and_multiple_games(self):
        self.assertEqual(release.select(self.games, ["rune-ball/src/main.ts"]),
                         (False, ["rune-ball"], True))
        self.assertEqual(release.select(self.games, ["rune-ball/src/main.ts", "axiom/index.html"]),
                         (False, ["axiom", "rune-ball"], True))

    def test_gallery_only_and_gallery_with_game(self):
        self.assertEqual(release.select(self.games, ["gallery/index.html"]), (False, [], True))
        self.assertEqual(release.select(self.games, ["gallery/index.html", "bitland/index.html"]),
                         (False, ["bitland"], True))

    def test_config_or_shared_workflow_rebuilds_all(self):
        for path in [".github/pages-games.json", ".github/workflows/game-pages.yml",
                     ".github/workflows/pages-bootstrap.yml", ".github/scripts/pages_build.py"]:
            with self.subTest(path=path):
                self.assertEqual(release.select(self.games, [path]), (True, list(self.games), True))

    def test_unrelated_docs_are_a_no_op_but_inner_rail_plans_keep_ci(self):
        self.assertEqual(release.select(self.games, ["README.md"]), (False, [], False))
        self.assertEqual(release.select(self.games, ["docs/plans/inner-rail/README.md"]),
                         (False, ["inner-rail"], True))


class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.git_root = patch.object(release, "ROOT", self.root)
        self.git_root.start()
        self.addCleanup(self.git_root.stop)
        self.games = {"axiom": {}, "rune-ball": {}}
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "Test")
        self.git("config", "user.email", "test@example.invalid")
        # Do not inherit global signing requirements.
        self.git("config", "commit.gpgsign", "false")
        self.base = self.commit("README.md")
        self.git("update-ref", release.MAIN_REF, self.base)

    def git(self, *args):
        return release.git(*args, text=True).stdout.strip()

    def commit(self, path, content="test"):
        f = self.root / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(content)
        self.git("add", path)
        self.git("commit", "-qm", path)
        return self.git("rev-parse", "HEAD")

    def record(self, sha):
        self.git("switch", "--orphan", "test-pages-state")
        state = self.commit("source-sha", sha + "\n")
        self.git("update-ref", release.STATE_REF, state)
        self.git("switch", "main")
        self.git("branch", "-D", "test-pages-state")

    def test_first_publish_and_manual_recovery_build_every_game(self):
        self.assertEqual(release.plan(self.games, self.base, False),
                         (True, ["axiom", "rune-ball"], True))
        self.record(self.base)
        self.assertEqual(release.plan(self.games, self.base, True),
                         (True, ["axiom", "rune-ball"], True))

    def test_catches_up_after_a_run_is_cancelled_or_fails(self):
        self.record(self.base)
        self.commit("axiom/src/main.ts")
        new = self.commit("rune-ball/src/main.ts")
        self.git("update-ref", release.MAIN_REF, new)
        self.assertEqual(release.plan(self.games, new, False),
                         (False, ["axiom", "rune-ball"], True))

    def test_does_not_publish_older_or_already_published_revisions(self):
        new = self.commit("rune-ball/src/main.ts")
        self.git("update-ref", release.MAIN_REF, new)
        self.record(new)
        self.assertEqual(release.plan(self.games, self.base, False), (False, [], False))
        self.assertEqual(release.plan(self.games, new, False), (False, [], False))

    def test_skips_revision_not_on_main_and_rebuilds_from_divergent_state(self):
        old = self.commit("axiom/src/main.ts")
        self.record(old)
        self.git("reset", "--hard", self.base)
        new = self.commit("rune-ball/src/main.ts")
        self.git("update-ref", release.MAIN_REF, new)
        self.assertEqual(release.plan(self.games, old, False), (False, [], False))
        self.assertEqual(release.plan(self.games, new, False),
                         (True, ["axiom", "rune-ball"], True))


if __name__ == "__main__":
    unittest.main()
