# SPDX-FileCopyrightText: (C) 2026 Intel Corporation
# SPDX-License-Identifier: Apache-2.0

"""Tests for the power transmission inspection scripts and configuration."""

import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock
import zipfile

APP_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(APP_DIR))
import download_model  # noqa: E402  pylint: disable=wrong-import-position
import prepare_data  # noqa: E402  pylint: disable=wrong-import-position


def make_archive(names=None, nested=False):
    """Return an in-memory dataset with one image per split."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("data.yaml", f"names: {names or prepare_data.SOURCE_NAMES!r}\n")
        for split in prepare_data.SPLITS:
            archive.writestr(f"{split}/images/a.b.JPG", b"image")
            archive.writestr(
                f"{split}/labels/a.b.txt",
                "3 0.1 0.2 0.5 0.2 0.5 0.6\n2 0 0 1 0 1 1\n1 0.5 0.5 0.2 0.2\n",
            )
    if not nested:
        return buffer
    outer = io.BytesIO()
    with zipfile.ZipFile(outer, "w") as archive:
        archive.writestr("folder/export.zip", buffer.getvalue())
    return outer


class PrepareDataTests(unittest.TestCase):
    """Label conversion and dataset layout."""

    def test_polygon_becomes_enclosing_box_and_is_clipped(self):
        box = prepare_data.to_box([-0.1, 0.2, 0.5, 0.2, 0.5, 0.6])
        for actual, expected in zip(box, (0.25, 0.4, 0.5, 0.4)):
            self.assertAlmostEqual(actual, expected)

    def test_malformed_label_is_rejected(self):
        with self.assertRaises(ValueError):
            prepare_data.to_box([0.1, 0.2, 0.3])

    def test_whole_insulator_is_dropped_and_ids_are_remapped(self):
        rows = prepare_data.convert_labels(
            "2 0 0 1 0 1 1\n3 0.5 0.5 0.2 0.2\n0 0.5 0.5 0.2 0.2\n")
        self.assertEqual([row.split()[0] for row in rows], ["2", "0"])

    def test_nested_archive_is_converted_with_original_splits(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            with prepare_data.open_source(make_archive(nested=True)) as source:
                counts = prepare_data.convert_dataset(source, output)
            for split in ("train", "val", "test"):
                self.assertTrue((output / "images" / split / "a_b.jpg").is_file())
                self.assertTrue((output / "labels" / split / "a_b.txt").is_file())
                self.assertEqual(counts[split, "missing-disc"], 1)

    def test_unexpected_class_names_are_rejected(self):
        with self.assertRaises(ValueError):
            prepare_data.open_source(make_archive(names=["Other"]))


class DownloadModelTests(unittest.TestCase):
    """Only verified files are installed."""

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.source = Path(temporary.name) / "source"
        self.source.mkdir()
        self.target = Path(temporary.name) / "models" / "detector"
        (self.source / "model.xml").write_bytes(b"model")
        artifacts = {"model.xml": (5, hashlib.sha256(b"model").hexdigest())}
        patcher = mock.patch.object(download_model, "ARTIFACTS", artifacts)
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_valid_model_is_installed_and_reused(self):
        download_model.install_model(self.target, self.source)
        with mock.patch.object(download_model, "fetch") as fetch:
            download_model.install_model(self.target)
        fetch.assert_not_called()

    def test_modified_model_is_not_installed(self):
        (self.source / "model.xml").write_bytes(b"wrong")
        with self.assertRaises(ValueError):
            download_model.install_model(self.target, self.source)
        self.assertFalse(self.target.exists())

    def test_download_uses_the_configured_revision(self):
        with mock.patch.object(download_model.urllib.request, "urlopen",
                               return_value=io.BytesIO(b"model")) as urlopen:
            download_model.install_model(self.target)
        self.assertEqual(
            urlopen.call_args.args[0],
            f"https://huggingface.co/{download_model.REPOSITORY}/resolve/"
            f"{download_model.REVISION}/model.xml",
        )


class ConfigurationTests(unittest.TestCase):
    """Settings that must agree across files."""

    def test_policy_covers_every_model_class(self):
        policy = json.loads((APP_DIR / "configs/policy_fallback.json").read_text())
        self.assertEqual(set(policy["thresholds"]), set(prepare_data.CLASSES))
        self.assertEqual(set(policy["actions"]), set(prepare_data.CLASSES))

    def test_pipeline_names_match_the_environment(self):
        config = json.loads((APP_DIR / "configs/pipeline-server-config.json").read_text())
        names = {pipeline["name"] for pipeline in config["config"]["pipelines"]}
        lines = (APP_DIR / ".env_power-transmission-inspection").read_text().splitlines()
        configured = {line.split("=", 1)[1] for line in lines
                      if line.startswith("DLSTREAMER_PIPELINE_NAME_")}
        self.assertEqual(names, configured)


if __name__ == "__main__":
    unittest.main()
