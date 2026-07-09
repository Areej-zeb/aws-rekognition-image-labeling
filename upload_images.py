"""Step 1: Create the S3 bucket (if needed) and upload the local images.

Usage:  python upload_images.py
"""

from pathlib import Path

import boto3
from botocore.exceptions import ClientError

from config import BUCKET_NAME, IMAGE_PREFIX, REGION

s3 = boto3.client("s3", region_name=REGION)


def ensure_bucket() -> None:
    """Create the bucket if it doesn't exist yet."""
    try:
        s3.head_bucket(Bucket=BUCKET_NAME)
        print(f"Bucket already exists: {BUCKET_NAME}")
        return
    except ClientError as err:
        status = err.response["ResponseMetadata"]["HTTPStatusCode"]
        if status == 403:
            raise SystemExit(
                f"Bucket name '{BUCKET_NAME}' is taken by another AWS account. "
                "Pick a different BUCKET_NAME in config.py."
            )
        if status != 404:
            raise

    # us-east-1 is the one region where CreateBucket must NOT
    # receive a LocationConstraint.
    if REGION == "us-east-1":
        s3.create_bucket(Bucket=BUCKET_NAME)
    else:
        s3.create_bucket(
            Bucket=BUCKET_NAME,
            CreateBucketConfiguration={"LocationConstraint": REGION},
        )
    print(f"Created bucket: {BUCKET_NAME} (region: {REGION})")


def upload_images() -> None:
    image_dir = Path(__file__).parent / "images"
    images = sorted(
        p for p in image_dir.iterdir()
        if p.suffix.lower() in (".jpg", ".jpeg", ".png")
    )
    if not images:
        raise SystemExit(f"No .jpg/.png files found in {image_dir}")

    for path in images:
        key = IMAGE_PREFIX + path.name
        s3.upload_file(str(path), BUCKET_NAME, key)
        print(f"Uploaded {path.name}  ->  s3://{BUCKET_NAME}/{key}")


if __name__ == "__main__":
    ensure_bucket()
    upload_images()
    print("\nDone. Next step:  python detect_labels.py")
