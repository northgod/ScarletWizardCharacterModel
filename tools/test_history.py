"""Offline contract tests with synthetic data only."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import zipfile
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
            context = patch.multiple(module, ROOT=root, TMP=self.tmp, TOOLS=root)
            context.start()
            self.addCleanup(context.stop)
        patch_archive = patch.object(store, "ARCHIVE", root)
        patch_archive.start()
        self.addCleanup(patch_archive.stop)
        self.name = "avatar_r02"
        self.folder = self.tmp / self.name
        self.folder.mkdir()
        self.file = self.folder / "test.png"
        self.file.write_bytes(b"abc")
        self.manifest = self.folder / "manifest.json"
        self.manifest.write_bytes(store.encode({
            "run": self.name, "outputs": {"test.png": store.sha256(self.file)}
        }))
        (root / "pending_example.json").write_bytes(
            store.encode({"completed": {self.name: store.sha256(self.manifest)}}))
        milestone = self.tmp / "avatar_r01"
        milestone.mkdir()
        (milestone / "proof.jpg").write_bytes(b"milestone")
        (milestone / "manifest.json").write_bytes(store.encode({
            "run": "avatar_r01", "outputs": {"proof.jpg": store.sha256(milestone / "proof.jpg")}
        }))
        self.profile = {"milestones": {"avatar_r01": "sample"}, "dependencies": {}, "current": {}}
        (root / "milestones.json").write_bytes(store.encode(self.profile))
        self.extra = root / "avatar_r02.zip"
        self.zip = root / "avatar_r01.zip"
        for path in (self.zip, self.extra):
            store.write_zip(path, path.stem, *store.sources(path.stem))
        (root / "archive_sha256.json").write_bytes(store.encode({
            path.stem: store.sha256(path) for path in (self.zip, self.extra)
        }))
        self.req = dict(interface=classifier.INTERFACE, mode="plan", write_policy="none",
                        project_key="ScarletWizardCharacterModel", folder=str(root), tmp=str(self.tmp),
                        unit="example", release_hold=True, tmp_only=True,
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

    def test_executed_plans_do_not_apply_to_restored_files(self):
        for old in classifier.FINISHED:
            self.assertEqual(self.actions(unit=old), {"hold"})
        log = self.tmp / "_janitor"
        log.mkdir()
        (log / "sample_result.json").write_bytes(store.encode({"unit": "example", "partial": False}))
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

    def test_existing_archive_is_not_a_milestone(self):
        archived = store.inventory(full=True, compare=True)
        self.assertIn(self.name, archived)
        self.assertNotIn(self.name, store.catalog()["milestones"])
        with self.assertRaises(ValueError):
            store.create_one(self.name, self.profile)
        with patch.object(store, "write_zip") as write:
            store.create_one("avatar_r01", self.profile)
            write.assert_not_called()
        with patch.object(classifier, "inventory", return_value={}):
            self.assertEqual(self.actions(), {"hold"})

    def test_new_reference_outside_manifest(self):
        (self.tmp / "avatar_r01/wig.json").write_bytes(store.encode({"hair_source": self.name}))
        self.assertEqual(self.actions(), {"hold"})

    def test_recorded_trial_needs_no_new_zip_but_still_requires_release(self):
        pin = {"manifest": store.sha256(self.manifest), "learning": "Documented limitation of trial"}
        (store.TOOLS / "pending_example.json").write_bytes(store.encode({"tested": {self.name: pin}}))
        with patch.object(classifier, "inventory", side_effect=AssertionError("No ZIP expected")):
            self.assertEqual(self.actions(release_hold=False), {"hold"})
            self.assertEqual(self.actions(), {"delete"})
            self.file.write_bytes(b"changed")
            self.assertEqual(self.actions(), {"hold"})

    def test_single_new_milestone_is_registered_and_verified(self):
        name = "avatar_r03"
        folder = self.tmp / name
        folder.mkdir()
        kit = folder / "studio.html"
        kit.write_bytes(b"kit")
        (folder / "manifest.json").write_bytes(store.encode({
            "run": name, "outputs": {kit.name: store.sha256(kit)}
        }))
        self.profile["milestones"][name] = "design transition"
        (store.TOOLS / "milestones.json").write_bytes(store.encode(self.profile))
        store.create_one(name, self.profile)
        seen = store.inventory(full=True, compare=True)
        with zipfile.ZipFile(store.ARCHIVE / (name + ".zip")) as z:
            self.assertEqual(set(z.namelist()), {name + "/studio.html", name + "/manifest.json"})
        self.assertEqual(set(seen[name]["hashes"]), {"studio.html", "manifest.json"})
        self.assertEqual(len(list(store.ARCHIVE.glob("avatar_r*.zip"))), 3)

    def test_checksum_and_exclusive_creation(self):
        with self.assertRaises(FileExistsError):
            store.write_zip(self.zip, self.zip.stem, *store.sources(self.zip.stem))
        self.zip.write_bytes(b"corrupt")
        with self.assertRaises(ValueError):
            self.actions()

    def test_changed_original_fails_comparison(self):
        (self.tmp / "avatar_r01/proof.jpg").write_bytes(b"changed")
        with self.assertRaises(ValueError):
            store.inventory(compare=True)

    def test_independent_verification_and_recreation(self):
        # A single kit must work with no other ZIP present.
        new_archive = store.ROOT / "other"
        new_archive.mkdir()
        name = self.zip.stem
        with patch.object(store, "ARCHIVE", new_archive):
            store.create_one(name, self.profile)
            row = store.inventory(only=name, full=True, compare=True)
            self.assertEqual(list(row), [name])
            self.assertEqual(store.sha256(new_archive / self.zip.name), store.sha256(self.zip))
            self.assertEqual(list(new_archive.iterdir()), [new_archive / self.zip.name])

    def test_another_version_or_loose_index_is_rejected(self):
        original = self.zip.read_bytes()
        for extra in ("avatar_r99/proof.jpg", "INDEX.json", "../hidden"):
            with self.subTest(extra):
                self.zip.write_bytes(original)
                with zipfile.ZipFile(self.zip, "a") as z:
                    z.writestr(extra, b"bad")
                with self.assertRaises(ValueError):
                    store.inspect_zip(self.zip.stem, store.sha256(self.zip), full=True)


if __name__ == "__main__":
    unittest.main()
