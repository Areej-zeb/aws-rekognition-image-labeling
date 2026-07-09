"""Shared settings for the Rekognition label-detection task."""

# S3 bucket names are global across ALL AWS accounts and must be lowercase
# (letters, numbers, dots, hyphens only). If creation fails because the name
# is taken, add something unique like your account ID: image-rekognition-az-481719141347
BUCKET_NAME = "image-rekognition-az"

# Rekognition and the bucket must be in the SAME region.
REGION = "us-east-1"

# Folder-like prefixes inside the bucket.
IMAGE_PREFIX = "images/"
RESULTS_PREFIX = "results/"
