# Task 1: Image Analysis with Amazon Rekognition

Upload diverse images to S3, call Rekognition `detect_labels` on them with
Boto3, and store the detected labels + confidence scores.

## Documentation

- **[WRITEUP.md](WRITEUP.md)** — explanation of the task: the overall logic,
  what each AWS service does, and the workflow.
- **[WALKTHROUGH.md](WALKTHROUGH.md)** — step-by-step visual guide with
  screenshots of each stage.

## Project layout

```
rekognition-labels/
├── images/            # 3 diverse test images (dog, city street, fruits)
├── results/           # JSON + CSV output lands here after you run the script
├── config.py          # bucket name + region (edit here if needed)
├── upload_images.py   # Step 1: create bucket + upload images
├── detect_labels.py   # Step 2: run Rekognition + store results
└── cleanup.py         # Optional: delete bucket + objects when done
```

## Prerequisites (already done on this machine)

- Python 3.10 ✔
- `boto3` installed (`pip install boto3 --user`) ✔
- 3 sample images downloaded into `images/` ✔

## Step 1: Get temporary credentials from the AWS access portal

Your sandbox uses IAM Identity Center (SSO), so you don't create permanent
access keys; you copy short-lived ones from the portal:

1. Open your **AWS access portal** (the page in your screenshot).
2. Expand the **ce-sbx-ai-engineering** account row.
3. Click **Access keys** (next to *AdministratorAccess*).
4. A dialog opens with several options. Choose
   **Option 1: Set AWS environment variables** and pick the
   **Windows (PowerShell)** tab.
5. Copy the three `$Env:AWS_ACCESS_KEY_ID = ...` lines and paste them into a
   PowerShell window.

Notes:
- The variables only exist in *that* PowerShell window, run the Python
  scripts from the same window.
- The credentials expire after a few hours. If you see an
  `ExpiredToken` error later, just repeat these steps for fresh ones.

## Step 2: Upload the images to S3

In the same PowerShell window:

```powershell
cd C:\Users\LENOVO\Desktop\week1\rekognition-labels
python upload_images.py
```

What it does:
- Creates bucket `image-rekognition-az` in `us-east-1`
  (bucket names must be lowercase and are globally unique; if the name is
  taken, add your account ID as a suffix in `config.py`).
- Uploads every `.jpg`/`.png` from `images/` to `s3://<bucket>/images/`.

## Step 3: Detect labels and store the results

```powershell
python detect_labels.py
```

What it does:
- Lists the images in the bucket.
- Calls `rekognition.detect_labels` on each one, pointing Rekognition
  directly at the S3 object (no need to re-send the bytes):

  ```python
  rekognition.detect_labels(
      Image={"S3Object": {"Bucket": BUCKET_NAME, "Name": key}},
      MaxLabels=10,
      MinConfidence=70,
  )
  ```

- Prints each image's labels + confidence to the terminal.
- Stores the results in three places:
  - `results/labels_<timestamp>.json` — full detail (includes parent labels)
  - `results/labels_<timestamp>.csv` — flat table, opens in Excel
  - `s3://<bucket>/results/labels_<timestamp>.json` — copy in S3

## Step 4: Verify in the AWS console

1. Sign in via the access portal → **AdministratorAccess** on the sandbox account.
2. **S3** → your bucket → confirm `images/` and `results/` objects exist.
3. Optionally open **Rekognition → Demos → Label detection** in the console
   and try one image there to compare with your script's output.

## Understanding the output

- **Label**: what Rekognition thinks is in the image (e.g. `Dog`, `Car`).
- **Confidence**: 0–100 score of how sure the model is. `MinConfidence=70`
  filters out weak guesses; lower it to see more (noisier) labels.
- **Parents**: the label hierarchy, e.g. `Dog` → parents `Pet, Canine, Animal, Mammal`.


## Cleanup (when the task is graded/done)

```powershell
python cleanup.py
```

Deletes all objects and the bucket.
