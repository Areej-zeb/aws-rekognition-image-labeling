"""Optional: delete everything this task created (all objects + the bucket).

Run this when you're finished, to keep the sandbox account tidy.

Usage:  python cleanup.py
"""

import boto3

from config import BUCKET_NAME, REGION

s3 = boto3.resource("s3", region_name=REGION)


def main() -> None:
    bucket = s3.Bucket(BUCKET_NAME)
    deleted = bucket.objects.all().delete()
    count = sum(len(batch.get("Deleted", [])) for batch in deleted)
    print(f"Deleted {count} object(s) from {BUCKET_NAME}")
    bucket.delete()
    print(f"Deleted bucket: {BUCKET_NAME}")


if __name__ == "__main__":
    main()
