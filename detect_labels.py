"""Step 2: Run Rekognition detect_labels on every image in the bucket and
store the labels + confidence scores.

Results are saved three ways:
  1. results/labels_<timestamp>.json  (full detail, local)
  2. results/labels_<timestamp>.csv   (flat table, local)
  3. s3://<bucket>/results/labels_<timestamp>.json  (copy in S3)

Usage:  python detect_labels.py
"""

import csv
import json
from datetime import datetime, timezone
from pathlib import Path

import boto3

from config import BUCKET_NAME, IMAGE_PREFIX, REGION, RESULTS_PREFIX

MAX_LABELS = 10        # top N labels per image
MIN_CONFIDENCE = 70.0  # ignore labels Rekognition is less than 70% sure about

s3 = boto3.client("s3", region_name=REGION)
rekognition = boto3.client("rekognition", region_name=REGION)


def list_image_keys() -> list[str]:
    resp = s3.list_objects_v2(Bucket=BUCKET_NAME, Prefix=IMAGE_PREFIX)
    return [
        obj["Key"]
        for obj in resp.get("Contents", [])
        if obj["Key"].lower().endswith((".jpg", ".jpeg", ".png"))
    ]


def detect_labels_for(key: str) -> list[dict]:
    """Call Rekognition on an image that already lives in S3."""
    resp = rekognition.detect_labels(
        Image={"S3Object": {"Bucket": BUCKET_NAME, "Name": key}},
        MaxLabels=MAX_LABELS,
        MinConfidence=MIN_CONFIDENCE,
    )
    return [
        {
            "label": label["Name"],
            "confidence": round(label["Confidence"], 2),
            "parents": [p["Name"] for p in label.get("Parents", [])],
        }
        for label in resp["Labels"]
    ]


def main() -> None:
    keys = list_image_keys()
    if not keys:
        raise SystemExit(
            f"No images found under s3://{BUCKET_NAME}/{IMAGE_PREFIX} — "
            "run 'python upload_images.py' first."
        )

    results = {
        "bucket": BUCKET_NAME,
        "region": REGION,
        "analyzed_at": datetime.now(timezone.utc).isoformat(),
        "settings": {"max_labels": MAX_LABELS, "min_confidence": MIN_CONFIDENCE},
        "images": {},
    }

    for key in keys:
        print(f"\n=== {key} ===")
        labels = detect_labels_for(key)
        results["images"][key] = labels
        for item in labels:
            print(f"  {item['label']:<20} {item['confidence']:>6.2f}%")

    # --- store locally (JSON + CSV) ---
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(exist_ok=True)

    json_path = results_dir / f"labels_{stamp}.json"
    json_path.write_text(json.dumps(results, indent=2), encoding="utf-8")

    csv_path = results_dir / f"labels_{stamp}.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["image_key", "label", "confidence", "parents"])
        for key, labels in results["images"].items():
            for item in labels:
                writer.writerow(
                    [key, item["label"], item["confidence"], "|".join(item["parents"])]
                )

    # --- store a copy back in S3 ---
    s3_key = f"{RESULTS_PREFIX}labels_{stamp}.json"
    s3.upload_file(str(json_path), BUCKET_NAME, s3_key)

    print(f"\nSaved: {json_path}")
    print(f"Saved: {csv_path}")
    print(f"Saved: s3://{BUCKET_NAME}/{s3_key}")


if __name__ == "__main__":
    main()
