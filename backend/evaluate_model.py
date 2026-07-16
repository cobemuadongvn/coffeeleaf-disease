import argparse
import csv
import json
from pathlib import Path
from time import perf_counter

import numpy as np
from PIL import Image, UnidentifiedImageError


CLASS_NAMES = ["Cerscospora", "Healthy", "Leaf rust", "Miner", "Phoma"]
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def parse_args():
    root_dir = Path(__file__).resolve().parents[1]

    parser = argparse.ArgumentParser(
        description="Evaluate coffee leaf disease model on a folder-based test set."
    )
    parser.add_argument(
        "--data-dir",
        default=str(root_dir / "test_images"),
        help="Folder containing one subfolder per class.",
    )
    parser.add_argument(
        "--model-path",
        default=str(root_dir / "models" / "3.keras"),
        help="Path to the Keras model file.",
    )
    parser.add_argument(
        "--output-dir",
        default=str(root_dir / "reports" / "evaluation"),
        help="Folder to write evaluation reports.",
    )
    return parser.parse_args()


def load_image(path: Path) -> np.ndarray:
    with Image.open(path) as image:
        image = image.convert("RGB").resize((128, 128))
        return np.array(image)


def collect_images(data_dir: Path):
    rows = []

    for class_index, class_name in enumerate(CLASS_NAMES):
        class_dir = data_dir / class_name
        if not class_dir.exists():
            continue

        for path in sorted(class_dir.rglob("*")):
            if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS:
                rows.append((path, class_index, class_name))

    return rows


def safe_divide(numerator: float, denominator: float) -> float:
    return numerator / denominator if denominator else 0.0


def compute_metrics(y_true, y_pred, confusion):
    total = len(y_true)
    correct = sum(int(a == b) for a, b in zip(y_true, y_pred))

    per_class = []
    precisions = []
    recalls = []
    f1_scores = []
    present_classes = []

    for index, class_name in enumerate(CLASS_NAMES):
        tp = confusion[index][index]
        fp = sum(confusion[row][index] for row in range(len(CLASS_NAMES)) if row != index)
        fn = sum(confusion[index][col] for col in range(len(CLASS_NAMES)) if col != index)
        support = sum(confusion[index])

        precision = safe_divide(tp, tp + fp)
        recall = safe_divide(tp, tp + fn)
        f1 = safe_divide(2 * precision * recall, precision + recall)

        precisions.append(precision)
        recalls.append(recall)
        f1_scores.append(f1)
        if support > 0:
            present_classes.append(
                {
                    "precision": precision,
                    "recall": recall,
                    "f1_score": f1,
                }
            )

        per_class.append(
            {
                "class": class_name,
                "precision": round(precision, 4),
                "recall": round(recall, 4),
                "f1_score": round(f1, 4),
                "support": int(support),
            }
        )

    macro_source = present_classes if present_classes else [
        {"precision": value, "recall": recall, "f1_score": f1}
        for value, recall, f1 in zip(precisions, recalls, f1_scores)
    ]

    return {
        "total_images": total,
        "correct": correct,
        "accuracy": round(safe_divide(correct, total), 4),
        "evaluated_classes": len(present_classes),
        "macro_precision": round(float(np.mean([row["precision"] for row in macro_source])), 4),
        "macro_recall": round(float(np.mean([row["recall"] for row in macro_source])), 4),
        "macro_f1": round(float(np.mean([row["f1_score"] for row in macro_source])), 4),
        "per_class": per_class,
    }


def write_predictions_csv(output_dir: Path, predictions):
    with (output_dir / "predictions.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "path",
                "true_class",
                "predicted_class",
                "confidence",
                "is_correct",
                "inference_ms",
            ],
        )
        writer.writeheader()
        writer.writerows(predictions)


def write_misclassified_csv(output_dir: Path, predictions):
    mistakes = [row for row in predictions if not row["is_correct"]]

    with (output_dir / "misclassified.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "path",
                "true_class",
                "predicted_class",
                "confidence",
                "inference_ms",
            ],
        )
        writer.writeheader()
        for row in mistakes:
            writer.writerow({key: row[key] for key in writer.fieldnames})


def write_confusion_matrix_csv(output_dir: Path, confusion):
    with (output_dir / "confusion_matrix.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["true/predicted", *CLASS_NAMES])
        for class_name, row in zip(CLASS_NAMES, confusion):
            writer.writerow([class_name, *row])


def write_confusion_matrix_png(output_dir: Path, confusion):
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        return False

    matrix = np.array(confusion)
    fig, ax = plt.subplots(figsize=(8, 6))
    image = ax.imshow(matrix, cmap="Greens")
    fig.colorbar(image, ax=ax)

    ax.set_xticks(np.arange(len(CLASS_NAMES)), labels=CLASS_NAMES, rotation=35, ha="right")
    ax.set_yticks(np.arange(len(CLASS_NAMES)), labels=CLASS_NAMES)
    ax.set_xlabel("Predicted label")
    ax.set_ylabel("True label")
    ax.set_title("Confusion Matrix")

    max_value = matrix.max() if matrix.size else 0
    threshold = max_value / 2 if max_value else 0
    for row in range(len(CLASS_NAMES)):
        for col in range(len(CLASS_NAMES)):
            color = "white" if matrix[row, col] > threshold else "black"
            ax.text(col, row, str(matrix[row, col]), ha="center", va="center", color=color)

    fig.tight_layout()
    fig.savefig(output_dir / "confusion_matrix.png", dpi=160)
    plt.close(fig)
    return True


def write_markdown_report(output_dir: Path, metrics, png_written: bool):
    lines = [
        "# Model Evaluation Report",
        "",
        f"- Total images: {metrics['total_images']}",
        f"- Correct: {metrics['correct']}",
        f"- Evaluated classes: {metrics['evaluated_classes']}",
        f"- Accuracy: {metrics['accuracy']:.4f}",
        f"- Macro precision: {metrics['macro_precision']:.4f}",
        f"- Macro recall: {metrics['macro_recall']:.4f}",
        f"- Macro F1-score: {metrics['macro_f1']:.4f}",
        "",
        "## Per-class metrics",
        "",
        "| Class | Precision | Recall | F1-score | Support |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]

    for row in metrics["per_class"]:
        lines.append(
            f"| {row['class']} | {row['precision']:.4f} | {row['recall']:.4f} | "
            f"{row['f1_score']:.4f} | {row['support']} |"
        )

    lines.extend(
        [
            "",
            "## Generated files",
            "",
            "- `metrics.json`",
            "- `predictions.csv`",
            "- `misclassified.csv`",
            "- `confusion_matrix.csv`",
        ]
    )

    if png_written:
        lines.append("- `confusion_matrix.png`")

    (output_dir / "classification_report.md").write_text("\n".join(lines), encoding="utf-8")


def main():
    args = parse_args()
    data_dir = Path(args.data_dir)
    model_path = Path(args.model_path)
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    if not model_path.exists():
        raise FileNotFoundError(f"Model not found: {model_path}")

    image_rows = collect_images(data_dir)
    if not image_rows:
        print(f"No test images found in {data_dir}.")
        print("Expected folder structure:")
        for class_name in CLASS_NAMES:
            print(f"  {data_dir / class_name}")
        print("Add test images, then run this script again.")
        return

    import tensorflow as tf

    model = tf.keras.models.load_model(model_path)
    predictions = []
    y_true = []
    y_pred = []
    confusion = [[0 for _ in CLASS_NAMES] for _ in CLASS_NAMES]

    for path, true_index, true_class in image_rows:
        try:
            image = load_image(path)
        except UnidentifiedImageError:
            print(f"Skipping invalid image: {path}")
            continue

        batch = np.expand_dims(image, 0)
        start = perf_counter()
        scores = model.predict(batch, verbose=0)[0]
        inference_ms = (perf_counter() - start) * 1000

        predicted_index = int(np.argmax(scores))
        predicted_class = CLASS_NAMES[predicted_index]
        confidence = round(float(np.max(scores)) * 100, 2)
        is_correct = true_index == predicted_index

        y_true.append(true_index)
        y_pred.append(predicted_index)
        confusion[true_index][predicted_index] += 1

        predictions.append(
            {
                "path": str(path),
                "true_class": true_class,
                "predicted_class": predicted_class,
                "confidence": confidence,
                "is_correct": is_correct,
                "inference_ms": round(inference_ms, 2),
            }
        )

    metrics = compute_metrics(y_true, y_pred, confusion)

    (output_dir / "metrics.json").write_text(
        json.dumps(metrics, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    write_predictions_csv(output_dir, predictions)
    write_misclassified_csv(output_dir, predictions)
    write_confusion_matrix_csv(output_dir, confusion)
    png_written = write_confusion_matrix_png(output_dir, confusion)
    write_markdown_report(output_dir, metrics, png_written)

    print(f"Evaluated {metrics['total_images']} images")
    print(f"Accuracy: {metrics['accuracy']:.4f}")
    print(f"Macro F1-score: {metrics['macro_f1']:.4f}")
    print(f"Report folder: {output_dir}")


if __name__ == "__main__":
    main()
