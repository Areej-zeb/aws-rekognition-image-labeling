# Image Analysis with Amazon Rekognition

**Author:** Areej Zeb
**Date:** 2026-07-09

---

## 1. Objective

Upload 2–3 diverse images to an S3 bucket, use a Python + Boto3 script to call
Amazon Rekognition's `detect_labels` API on each image, and store the detected
labels and their confidence scores.

## 2. Logic of the task

At a high level this task connects three things: a place to **keep** the images,
a service that can **understand** the images, and a script that **coordinates**
the two and **records** the answers.

- Get the images into a bucket in Amazon S3.
- Once the images are in S3, **Amazon Rekognition** is asked "what is in this picture?" for each image. It replies with a
  list of **labels** (e.g. `Dog`, `City`, `Fruit`) and a **confidence score**
  (0–100%) for each.
- Those answers are only useful if they're **saved**, so the script writes them to
  disk as JSON and CSV, and also pushes a copy back into S3.

In other words, the pipeline is: **store the input → analyse it → store the
output.** The work is wiring up storage,
authentication, region configuration, and result handling around that call.

**Data flow:**

```
Local images/  ──►  S3 (image-rekognition-az/images/)  ──►  Rekognition detect_labels
                                                                     │
                          results/*.json + results/*.csv  ◄──────────┤
                          s3://.../results/*.json         ◄──────────┘
```

## 3. AWS services used, and what each one does

**Amazon S3 (Simple Storage Service)**
S3 holds files  inside buckets. Here the bucket
`image-rekognition-az` acts as the central store for both the **inputs** (under
the `images/` prefix) and the **outputs** (under the `results/` prefix). We use
S3 rather than passing raw image bytes to Rekognition because it's the standard,
scalable pattern, the image lives in one place and any service can point at it.

**Amazon Rekognition**
Rekognition is a managed computer-vision service. Its `detect_labels` operation
takes an image and returns the objects, scenes, and concepts it recognises, each
with a confidence score and a **parent hierarchy** (e.g. `Dog` sits under
`Animal`, `Canine`, `Mammal`, `Pet`).

**Boto3**
Boto3 is the AWS SDK for Python. It's what lets the scripts talk to S3 and
Rekognition (`boto3.client("s3")`, `boto3.client("rekognition")`).

## 4. Project structure

The solution is split into small, single-purpose scripts so each step of the
pipeline can be run and verified independently:

| File | Purpose |
|---|---|
| `config.py` | Shared settings: bucket name, region, S3 prefixes. |
| `upload_images.py` | Creates the S3 bucket and uploads the local images. |
| `detect_labels.py` | Calls Rekognition on each image and stores the results. |
| `cleanup.py` | Deletes all objects and the bucket when finished. |

## 5. The workflow, step by step

### Step 0: Environment & credentials

- **Python 3.10** with `boto3` installed (`pip install boto3 --user`).
- Temporary credentials for the sandbox's `AdministratorAccess` role are pasted
  into the PowerShell session as environment variables, so every Boto3 call in
  that window is authenticated.

### Step 1: Central configuration (`config.py`)

All the shared settings live in one place so the two scripts stay in sync:

```python
BUCKET_NAME = "image-rekognition-az"  
REGION      = "us-east-1"          
IMAGE_PREFIX   = "images/"         
RESULTS_PREFIX = "results/"         
```

Keeping the region in one constant matters: **Rekognition and the bucket must be
in the same region**, otherwise `detect_labels` fails with
`InvalidS3ObjectException`.

### Step 2: Upload the images (`upload_images.py`)

This script gets the local images into S3. Its logic:

1. **Ensure the bucket exists** it first does a `head_bucket` check.
2. **Upload every image** it loops over the `.jpg`/`.png` files in the local
   `images/` folder and uploads each to `s3://image-rekognition-az/images/`.

End result: the images now live in the bucket, ready to be analysed.

### Step 3: Detect labels and store results (`detect_labels.py`)

This is the core script. Its logic:

1. **List the images** already in the bucket under `images/`.
2. **Call Rekognition** on each one, pointing it directly at the S3 object:

   ```python
   resp = rekognition.detect_labels(
       Image={"S3Object": {"Bucket": BUCKET_NAME, "Name": key}},
       MaxLabels=10,        # top 10 labels per image
       MinConfidence=70.0,  # drop anything the model is < 70% sure of
   )
   ```

   `MaxLabels` caps how many labels come back; `MinConfidence` filters out weak
   guesses so the results stay meaningful.
3. **Print** each image's labels + confidence to the terminal for a quick look.
4. **Store the results** in three places (see Section 8).

### Step 4: Cleanup (`cleanup.py`)

When the task is done, this deletes all objects and the bucket so the sandbox is
left clean and no storage lingers.

## 6. Input images

Three deliberately diverse images were chosen to exercise different label
categories:

| Image | Content | Why chosen |
|---|---|---|
| `city-street.jpg` | Urban street scene | Complex scene, many objects & structures |
| `dog.jpg` | A dog | Single clear subject with a deep label hierarchy |
| `fruits.jpg` | Citrus fruits | Object/food recognition |

## 7. Results

The script analysed all three images successfully. Selected labels below
(top results per image, confidence in %):

**`city-street.jpg`**

| Label | Confidence |
|---|---|
| City | 100.00 |
| Metropolis | 100.00 |
| Urban | 100.00 |
| Road | 99.89 |
| Street | 99.38 |
| Intersection | 98.40 |
| Person | 96.51 |
| Building | 92.46 |
| Car | 85.65 |
| Advertisement | 83.85 |

**`dog.jpg`**

| Label | Confidence |
|---|---|
| Animal | 99.99 |
| Canine | 99.99 |
| Dog | 99.99 |
| Labrador Retriever | 99.99 |
| Mammal | 99.99 |
| Pet | 99.99 |

**`fruits.jpg`**

| Label | Confidence |
|---|---|
| Citrus Fruit | 100.00 |
| Food | 100.00 |
| Fruit | 100.00 |
| Plant | 100.00 |
| Produce | 100.00 |
| Grapefruit | 99.98 |
| Orange | 99.21 |

Rekognition not only identified the top-level subject but also the specific
breed (*Labrador Retriever*) and fruit type (*Grapefruit*, *Orange*), each with
its parent hierarchy (e.g. `Dog` → `Animal, Canine, Mammal, Pet`).

## 8. Where results are stored

Every run writes a timestamped result set to three locations:

1. `results/labels_<timestamp>.json`: full detail incl. parent labels.
2. `results/labels_<timestamp>.csv`: flat table (opens in Excel).
3. `s3://image-rekognition-az/results/labels_<timestamp>.json`: copy in S3.

Storing both locally and in S3 means the raw evidence lives with the images in
the cloud, while the CSV/JSON on disk are easy to open and review.

## 9. Cleanup

`python cleanup.py` deletes all objects and the bucket so the sandbox is left
clean.

## 10. Key takeaways

- The task is a **store → analyse → store** pipeline; Rekognition supplies the
  intelligence as a single managed API call, and the surrounding code handles
  storage, config, and results.
- Rekognition returns a **hierarchy** of labels (Parents), not just flat tags,
  useful for building category filters.
- Pointing Rekognition at an existing **S3 object** avoids re-sending image bytes.
