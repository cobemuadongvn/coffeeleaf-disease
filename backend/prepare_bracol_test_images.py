from collections import defaultdict
from pathlib import Path
import shutil

import kagglehub


DATASET = "jonatanfragoso/bracol-for-yolov8-detection"
CLASS_MAP = {
    0: "Cerscospora",
    1: "Miner",
    2: "Phoma",
    3: "Leaf rust",
}
LIMIT_PER_CLASS = {
    "Cerscospora": 30,
    "Miner": 30,
    "Phoma": 30,
    "Leaf rust": 30,
}
IMAGE_EXTENSIONS = [".jpg", ".jpeg", ".png", ".webp"]


def read_single_class_label(label_path: Path):
    classes = []
    for line in label_path.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if parts:
            classes.append(int(float(parts[0])))

    if not classes or len(set(classes)) != 1:
        return None

    return classes[0]


def find_image(images_dir: Path, stem: str):
    for extension in IMAGE_EXTENSIONS:
        candidate = images_dir / f"{stem}{extension}"
        if candidate.exists():
            return candidate
    return None


def main():
    root_dir = Path(__file__).resolve().parents[1]
    target_root = root_dir / "test_images"

    dataset_path = Path(kagglehub.dataset_download(DATASET))
    source_root = dataset_path / "BRACOL_REVIEWED_ANNOTATIONS" / "BRACOL_REVIEWED"

    selected = defaultdict(list)
    rows = []

    for split in ["test", "valid"]:
        labels_dir = source_root / split / "labels"
        images_dir = source_root / split / "images"

        for label_path in sorted(labels_dir.glob("*.txt")):
            source_class_id = read_single_class_label(label_path)
            if source_class_id is None:
                continue

            target_class = CLASS_MAP[source_class_id]
            if len(selected[target_class]) >= LIMIT_PER_CLASS[target_class]:
                continue

            image_path = find_image(images_dir, label_path.stem)
            if image_path is None:
                continue

            target_dir = target_root / target_class
            target_dir.mkdir(parents=True, exist_ok=True)
            target_name = f"bracol_reviewed_{split}_{label_path.stem}{image_path.suffix.lower()}"
            target_path = target_dir / target_name
            shutil.copy2(image_path, target_path)

            selected[target_class].append(target_path)
            rows.append((target_path, target_class, split, image_path, label_path))

    metadata_path = target_root / "bracol_reviewed_metadata.csv"
    metadata_path.write_text(
        "target_path,class,source_split,source_image,source_label,license,source_url\n"
        + "\n".join(
            f'"{target}","{class_name}","{split}","{source_image}","{source_label}",'
            f'"CC BY 4.0","https://www.kaggle.com/datasets/{DATASET}"'
            for target, class_name, split, source_image, source_label in rows
        ),
        encoding="utf-8",
    )

    for class_name in ["Cerscospora", "Healthy", "Leaf rust", "Miner", "Phoma"]:
        count = len(
            [
                path
                for path in (target_root / class_name).glob("*")
                if path.suffix.lower() in IMAGE_EXTENSIONS
            ]
        )
        print(f"{class_name}: {count}")

    print(f"Metadata: {metadata_path}")


if __name__ == "__main__":
    main()
