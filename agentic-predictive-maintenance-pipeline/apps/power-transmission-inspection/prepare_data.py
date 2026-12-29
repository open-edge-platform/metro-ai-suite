#!/usr/bin/env python3
# SPDX-FileCopyrightText: (C) 2026 Intel Corporation
# SPDX-License-Identifier: Apache-2.0

"""Convert the porcelain insulator dataset to boxes and build the sample video.

Source: "Porcelain Disk type insulators (Classification and Detection task)" by
Shafi Jiskani, Mendeley Data, V1, doi:10.17632/5pwrd7gmw2.1, CC BY 4.0.

Changes made to the source data:
  - polygons are replaced with their enclosing bounding boxes
  - the "Insulator" class (the whole string) is dropped
  - "Shaded" is renamed to "missing-disc", because inspected samples show a lost disc
The original train/valid/test split is kept.
"""

import argparse
import collections
import io
from pathlib import Path, PurePosixPath
import sys
import tempfile
import zipfile

APP_DIR = Path(__file__).resolve().parent
ROOT_DIR = APP_DIR.parents[1]
sys.path.insert(0, str(ROOT_DIR / "scripts"))
import download_and_prep_data as shared  # noqa: E402  pylint: disable=wrong-import-position

CLASSES = ["broken", "dirty-flashed", "missing-disc"]
SOURCE_NAMES = ["Broken", "Dirty/Flashed", "Insulator", "Shaded"]
CLASS_MAP = {0: 0, 1: 1, 3: 2}  # source ID -> new ID; 2 (Insulator) is dropped
SPLITS = {"train": "train", "valid": "val", "test": "test"}
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png"}
FRAME_SIZE = 1280
PADDING = (114, 114, 114)


def to_box(values):
    """Return normalized (cx, cy, w, h) for a polygon or an existing box."""
    if len(values) == 4:
        cx, cy, width, height = values
        xs, ys = (cx - width / 2, cx + width / 2), (cy - height / 2, cy + height / 2)
    elif len(values) >= 6 and len(values) % 2 == 0:
        xs, ys = values[0::2], values[1::2]
    else:
        raise ValueError(f"Unexpected label with {len(values)} coordinates")
    x0, x1 = max(0.0, min(xs)), min(1.0, max(xs))
    y0, y1 = max(0.0, min(ys)), min(1.0, max(ys))
    return (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0


def convert_labels(text):
    """Convert one source label file to three-class YOLO box rows."""
    rows = []
    for line in text.splitlines():
        fields = line.split()
        if not fields or int(fields[0]) not in CLASS_MAP:
            continue
        cx, cy, width, height = to_box([float(value) for value in fields[1:]])
        if width > 0 and height > 0:
            class_id = CLASS_MAP[int(fields[0])]
            rows.append(f"{class_id} {cx:.6f} {cy:.6f} {width:.6f} {height:.6f}")
    return rows


def open_source(path):
    """Open the dataset, looking inside the outer Mendeley archive if needed."""
    archive = zipfile.ZipFile(path)
    if "data.yaml" not in archive.namelist():
        inner = [name for name in archive.namelist() if name.endswith(".zip")]
        if len(inner) != 1:
            raise ValueError(f"Expected one inner ZIP file in {path}, found {len(inner)}")
        archive = zipfile.ZipFile(io.BytesIO(archive.read(inner[0])))
    if f"names: {SOURCE_NAMES!r}" not in archive.read("data.yaml").decode():
        raise ValueError("Class names differ from the expected dataset version")
    return archive


def convert_dataset(source, output):
    """Write YOLO images, labels, and data.yaml; return the box counts."""
    counts = collections.Counter()
    for name in sorted(source.namelist()):
        path = PurePosixPath(name)
        if path.suffix.lower() not in IMAGE_SUFFIXES or path.parent.name != "images":
            continue
        split = SPLITS[path.parent.parent.name]
        label = path.parent.parent / "labels" / f"{path.stem}.txt"
        rows = convert_labels(source.read(str(label)).decode())
        stem = path.stem.replace(".", "_")
        for kind, file_name, content in (
            ("images", stem + path.suffix.lower(), source.read(name)),
            ("labels", f"{stem}.txt", "\n".join(rows).encode()),
        ):
            target = output / kind / split / file_name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        counts[split, "images"] += 1
        counts.update((split, CLASSES[int(row.split()[0])]) for row in rows)
    names = "\n".join(f"  {index}: {name}" for index, name in enumerate(CLASSES))
    (output / "data.yaml").write_text(
        "path: .\ntrain: images/train\nval: images/val\ntest: images/test\n"
        f"nc: {len(CLASSES)}\nnames:\n{names}\n", encoding="utf-8",
    )
    return counts


def create_video(images_dir, video_path, fps):
    """Build the sample video from images padded to one size, without distortion."""
    cv2 = shared.cv2
    if cv2 is None:
        raise RuntimeError("opencv-python is not installed; see README.md")
    with tempfile.TemporaryDirectory() as temporary:
        for path in sorted(images_dir.iterdir()):
            image = cv2.imread(str(path))
            if image is None:
                raise ValueError(f"Could not read {path}")
            height, width = image.shape[:2]
            scale = FRAME_SIZE / max(height, width)
            width, height = round(width * scale), round(height * scale)
            left, top = (FRAME_SIZE - width) // 2, (FRAME_SIZE - height) // 2
            frame = cv2.copyMakeBorder(
                cv2.resize(image, (width, height)), top, FRAME_SIZE - height - top,
                left, FRAME_SIZE - width - left, cv2.BORDER_CONSTANT, value=PADDING,
            )
            cv2.imwrite(str(Path(temporary) / f"{path.stem}.png"), frame)
        if not shared.create_video_from_images(Path(temporary), video_path, fps=fps):
            raise RuntimeError("Failed to create the sample video")


def main():
    """Prepare the dataset and the sample video from a downloaded archive."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("source", type=Path, help="Dataset ZIP file downloaded from Mendeley Data")
    parser.add_argument("--fps", type=int, default=2, help="Sample video frame rate (default: 2)")
    args = parser.parse_args()
    output = ROOT_DIR / "datasets" / "power_transmission_inspection"
    video = APP_DIR / "resources" / "videos" / "datastream.mp4"
    if output.exists():
        raise SystemExit(f"{output} already exists; move or remove it first")
    try:
        with open_source(args.source) as source:
            counts = convert_dataset(source, output)
        for split in SPLITS.values():
            print(split, {name: counts[split, name] for name in ["images", *CLASSES]})
        create_video(output / "images" / "test", video, args.fps)
    except (OSError, KeyError, ValueError, RuntimeError, zipfile.BadZipFile) as error:
        raise SystemExit(f"Dataset preparation failed: {error}") from error


if __name__ == "__main__":
    main()
