"""Offline contract tests with synthetic data only."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import janitor_classifier as classifier
import milestones as store


class HistoryTests(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        root = Path(scratch.name)
        self.tmp = root / "tmp"
        self.tmp.mkdir()
        for module in (store, classifier):
            context = patch.multiple(module, ROOT=root, TMP=self.tmp, TOOLS=root, ARCHIVE=root)
            context.start()
            self.addCleanup(context.stop)
        self.name = "avatar_r02"
        self.folder = self.tmp / self.name
        self.folder.mkdir()
        self.file = self.folder / "test.png"
        self.file.write_bytes(b"abc")
        self.manifest = self.folder / "manifest.json"
        self.manifest.write_bytes(store.encode({
            "run": self.name, "outputs": {"test.png": store.sha256(self.file)}
        }))
        (root / (classifier.UNIT + ".json")).write_bytes(
            store.encode({"completed": {self.name: store.sha256(self.manifest)}}))
        self.stages = {"sample": ["avatar_r01"]}
        milestone = self.tmp / "avatar_r01"
        milestone.mkdir()
        (milestone / "proof.jpg").write_bytes(b"milestone")
        (root / "milestones.json").write_bytes(store.encode({"01_test": self.stages}))
        self.zip = root / "01_test.zip"
        store.write_zip(self.zip, store.sources(self.stages), self.stages)
        (root / "archive_sha256.json").write_bytes(store.encode({"01_test": store.sha256(self.zip)}))
        self.req = dict(interface=classifier.INTERFACE, mode="plan", write_policy="none",
                        project_key="ScarletWizardCharacterModel", folder=str(root), tmp=str(self.tmp),
                        unit=classifier.UNIT, release_hold=True, tmp_only=True,
                        items=[dict(path=p.relative_to(self.tmp).as_posix(), symlink=False,
                                    record_ref=False, bytes=p.stat().st_size) for p in self.folder.iterdir()])

    def actions(self, **overrides):
        results = classifier.respond({**self.req, **overrides})["items"]
        return {row["action"] for row in results}

    def test_release_requires_scope_and_explicit_opt_in(self):
        self.assertEqual(self.actions(), {"delete"})
        for kw in (dict(release_hold=False), dict(unit=None), dict(tmp_only=False)):
            self.assertEqual(self.actions(**kw), {"hold"})
        with self.assertRaises(ValueError):
            self.actions(project_key="other")

    def test_hold_entire_round_on_unsafe_or_incomplete_inventory(self):
        for flag in ("symlink", "record_ref"):
            rows = self.req["items"]
            self.assertEqual(self.actions(items=[dict(rows[0], **{flag: True}), rows[1]]), {"hold"})
        self.assertEqual(self.actions(items=rows[:1]), {"hold"})
        (self.folder / "extra.txt").write_bytes(b"unrecorded")
        self.assertEqual(self.actions(), {"hold"})

    def test_changed_manifest_or_same_size_content(self):
        self.file.write_bytes(b"xyz")
        self.assertEqual(self.actions(), {"hold"})
        self.manifest.write_bytes(store.encode({"run": self.name, "outputs": {"test.png": store.sha256(self.file)}}))
        self.assertEqual(self.actions(), {"hold"})

    def test_retain_milestones_and_new_runs(self):
        for path in ("avatar_r01/proof.jpg", "avatar_r99/extra.png", "clip.mp4", "../escape"):
            self.assertEqual(self.actions(items=[dict(path=path)]), {"hold"})
        (self.tmp / "avatar_r99").mkdir()
        (self.tmp / "avatar_r99/manifest.json").write_bytes(store.encode({"kit": self.name}))
        self.assertEqual(self.actions(), {"hold"})

    def test_checksum_and_exclusive_creation(self):
        sources = store.sources(self.stages)
        self.assertEqual(store.verify_zip(self.zip, sources, self.stages), store.sha256(self.zip))
        with self.assertRaises(FileExistsError):
            store.write_zip(self.zip, sources, self.stages)
        self.zip.write_bytes(b"corrupt")
        with self.assertRaises(ValueError):
            self.actions()

    def test_changed_original_fails_comparison(self):
        sources = store.sources(self.stages)
        next(iter(sources.values())).write_bytes(b"changed")
        with self.assertRaises(ValueError):
            store.verify_zip(self.zip, sources, self.stages)


if __name__ == "__main__":
    unittest.main()
