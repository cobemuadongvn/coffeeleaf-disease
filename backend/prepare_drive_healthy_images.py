from pathlib import Path
import csv

import gdown


FOLDER_ID = "1DNXFAmK0EX1avAmlU-0G1PL48z-2nUlV"
LIMIT = 30
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


def main():
    root_dir = Path(__file__).resolve().parents[1]
    target_dir = root_dir / "test_images" / "Healthy"
    target_dir.mkdir(parents=True, exist_ok=True)

    files = gdown.download_folder(
        id=FOLDER_ID,
        output=str(root_dir / ".tmp_healthy_drive"),
        quiet=True,
        skip_download=True,
    )
    selected = [
        file for file in files if Path(file.path).suffix.lower() in IMAGE_EXTENSIONS
    ][:LIMIT]

    rows = []
    for index, file in enumerate(selected, start=1):
        extension = Path(file.path).suffix.lower() or ".jpg"
        output_path = target_dir / f"drive_healthy_{index:03d}{extension}"

        if not output_path.exists():
            gdown.download(id=file.id, output=str(output_path), quiet=True)

        rows.append(
            {
                "target_path": str(output_path),
                "class": "Healthy",
                "source_folder": f"https://drive.google.com/drive/folders/{FOLDER_ID}",
                "source_file_id": file.id,
                "source_name": file.path,
            }
        )

    metadata_path = root_dir / "test_images" / "healthy_drive_metadata.csv"
    with metadata_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "target_path",
                "class",
                "source_folder",
                "source_file_id",
                "source_name",
            ],
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"Downloaded/kept {len(rows)} Healthy images")
    print(f"Metadata: {metadata_path}")


if __name__ == "__main__":
    main()
