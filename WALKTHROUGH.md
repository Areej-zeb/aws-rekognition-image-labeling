# Image Analysis with Amazon Rekognition — Step-by-Step Walkthrough

**Author:** Areej Zeb
**Date:** 2026-07-09

---

## How to read this document

This is a visual, step-by-step record of how the Rekognition label-detection
task was carried out.

> **Note on tooling:** the task itself was **implemented and run using the AWS
> CLI / Boto3 in the terminal** (Python scripts). The **terminal screenshots**
> below show each step *executing*, and the **AWS Console screenshots** show the
> resulting resources (the S3 bucket, the uploaded images, the stored results,
> and Rekognition) so the outcome of each step can be **visually verified in the
> console**.

Each step lists the screenshot to attach, **what it shows**, **what the step
does**, and **why it's needed for the overall task**.

**Where to save screenshots:** put the image files in the `screenshots/` folder
next to this file, using the names shown (e.g. `01-access-portal.png`). The
document will then display them automatically.

---

## Step 1 — Sign in to the sandbox (AWS access portal)

- Log in to the AWS access portal account and the **AdministratorAccess** role.
- **What this step does:** gives you access to the sandbox AWS account the
  company provided.
- **Why it's needed:** everything else (S3, Rekognition) lives inside this
  account — this is the front door.

---

## Step 2 — Get temporary credentials for the CLI

![Step 2 — Access keys dialog](screenshots/image1.png)

- **What the screenshot shows:** the **"Get credentials"** dialog (click
  *Access keys* next to AdministratorAccess), with **Option 1 — Set AWS
  environment variables** and the **PowerShell** tab selected.
- **What this step does:** provides short-lived `AWS_ACCESS_KEY_ID`,
  `AWS_SECRET_ACCESS_KEY`, and `AWS_SESSION_TOKEN` values.
- **Why it's needed:** the CLI/Boto3 scripts must **authenticate** to AWS. Since
  the sandbox uses SSO (IAM Identity Center), we copy temporary keys instead of
  creating permanent ones.

---

## Step 3: Load credentials & confirm the environment on CLI

- Paste the three
  `$Env:AWS_...` lines, plus `python --version` and `pip show boto3` confirming
  the tools are installed.
- **What this step does:** authenticates *this* terminal session and verifies
  Python 3.10 + Boto3 are ready.
- **Why it's needed:** without valid credentials in the session, every AWS call
  fails with `Unable to locate credentials`; without Boto3, the scripts can't
  run.

---

## Step 4: Upload the images to S3 ⌨️

![Step 4 — Running upload_images.py](screenshots/image2.png)

- **What the screenshot shows:** running `python upload_images.py`, with output
  `Created bucket: image-rekognition-az` and `Uploaded ... -> s3://.../images/...`
  for all three images.
- **What this step does:** creates the S3 bucket (if it doesn't exist) and
  uploads the local test images into it.
- **Why it's needed:** Rekognition reads images **from S3**, so the images have
  to be in the bucket before they can be analysed. This is the **"store the
  input"** stage of the pipeline.

---

## Step 5: Verify the bucket exists (S3 console)

![Step 5 — S3 bucket in console](screenshots/image3.png)

- **What the screenshot shows:** the **S3 console** with the
  **image-rekognition-az** bucket in the bucket list.
- **What this step does:** confirms in the GUI that the bucket the CLI created is
  really there.
- **Why it's needed:** visual proof that the storage layer was set up correctly
  in the account.

---

## Step 6: Verify the uploaded images (S3 console) 🖥️

![Step 6 — Images in the bucket](screenshots/image4.png)

- **What the screenshot shows:** inside the bucket, the **`images/`** folder
  containing `city-street.jpg`, `dog.jpg`, and `fruits.jpg`.
- **What this step does:** confirms the three input images landed in S3 under the
  `images/` prefix.
- **Why it's needed:** proves the inputs are in place and correctly organised for
  the analysis step.

---

## Step 7: Run Rekognition label detection ⌨️

![Step 7 — Running detect_labels.py](screenshots/image5.png)

- **What the screenshot shows:** running `python detect_labels.py`, with a block
  of **labels + confidence %** printed for each image, followed by the three
  `Saved:` lines (JSON, CSV, and the S3 copy).
- **What this step does:** calls Rekognition's `detect_labels` on each image in
  the bucket and writes the results to disk and back to S3.
- **Why it's needed:** this is the **core of the task**.
  It produces the detected labels and confidence scores that the task asks for.

---

## Step 8: See Rekognition working in the console

![Step 8 — Rekognition label detection demo](screenshots/image6.png)

- **What the screenshot shows:** **Rekognition → Demos → Label detection** in the
  console, with one of the images uploaded and the detected labels + confidence
  shown in the panel.
- **What this step does:** demonstrates the same service the script uses, in the
  GUI, on one example image.
- **Why it's needed:** gives a clear visual of *what Rekognition actually does*
  and confirms the script's results match the console's.

---

## Step 9: Verify the results were stored in S3

![Step 9 — Results in the bucket](screenshots/image7.png)

- **What the screenshot shows:** inside the bucket, the **`results/`** folder
  containing `labels_<timestamp>.json`.
- **What this step does:** confirms the output copy was written back to S3.
- **Why it's needed:** shows the **"store the output"** stage worked..

---

## Step 10: Review the saved labels & confidence scores / local

![Step 10 — Results JSON/CSV content](screenshots/image8.png)

- **What the screenshot shows:** the results content in the
  `labels_<timestamp>.csv` with the label + confidence columns
  visible.
- **What this step does:** shows the actual detected data (e.g. `Dog 99.99`,
  `City 100.00`).
- **Why it's needed:** this is the **deliverable**, proof that labels and
  confidence scores were detected and stored.
