# Waste Detection and Recycling Recommendation System

Finds **every** piece of waste in a photo (multi-object detection with YOLO11), counts the objects per
class, and gives reuse, upcycling and industrial-recycling advice for each class.

- **Training and evaluation:** one Google Colab notebook (free T4 GPU), with all results saved to Google Drive.
- **Website:** Next.js. The model runs **inside the browser** (ONNX Runtime Web), so no Python is needed on the PC.
- **Explanations** in the notebook are in simple Roman Urdu; code and docs are in English.

Setup steps for a new person (Colab and PC): **[SETUP_GUIDE.md](SETUP_GUIDE.md)**.

## Architecture

```
                         Google Colab (GPU)                                   Google Drive
 ┌──────────────────────────────────────────────────────────────────┐   ┌──────────────────────┐
 │ TACO download ─► validate ─► preprocess ─► split ─► train YOLO11s │──►│ dataset zip          │
 │ (1,500 photos,   (EXIF,      (resize,      (70/15/15, (transfer   │   │ runs/ (checkpoints)  │
 │  4,784 boxes)    corrupt,    duplicates,   no leakage) learning)  │   │ models/*.pt          │
 │                  boxes)      YOLO labels)                         │   │ models/web/model.onnx│
 │ test-set evaluation ─► Colab interface (upload + slider)           │   │ results/, predictions│
 └──────────────────────────────────────────────────────────────────┘   └──────────┬───────────┘
                                                                                    │ model.onnx
                                                                                    │ model_info.json
 Browser (Next.js website, frontend/)                                               ▼
 ┌──────────────────────────────────────────────────────────────────────────────────────────────┐
 │ photo ─► letterbox 640 ─► ONNX Runtime Web (WASM) ─► boxes + class + confidence ─► NMS        │
 │       ─► confidence slider ─► count per class ─► recommendation lookup (recommendations.json) │
 └──────────────────────────────────────────────────────────────────────────────────────────────┘
```

The recommendation data lives in **one file**, `recommendation_engine/recommendations.json`, used by:

- `recommendation_engine/engine.py` (Python, used in the notebook)
- `frontend/src/lib/recommendations.ts` (TypeScript, the same name-matching rules)

## Project layout

| Path | What it is |
|---|---|
| `notebooks/Waste_Detection_and_Recycling.ipynb` | The Colab notebook. Generated: do not edit it by hand. |
| `notebook_src/notebook.src` | Notebook source (cells separated by `#%% md` / `#%% code`). |
| `tools/build_notebook.py` | Builds the notebook, embeds the engine files and checks the code and class mapping. |
| `recommendation_engine/` | `recommendations.json`, `engine.py`, `test_engine.py`. |
| `frontend/` | Next.js 16 website (React 19, Tailwind 4, onnxruntime-web). |

## Dataset

**TACO** (Trash Annotations in Context): 1,500 real-world photos with 4,784 bounding boxes in 60 categories,
and often many objects per photo. The notebook maps the 60 categories to **24 project classes**
(Section 8): categories with too few examples are merged, and the rest fall back to "Other litter".

- Annotations: official repo `pedropro/TACO`, pinned to commit `70479ad` (MIT license).
- Images: Hugging Face mirror `Zesky665/TACO` (`COCO_format.zip`, pinned revision, SHA-256 checked).
  If that mirror is down, the notebook downloads from TACO's own image links instead.
- Cite: Proença & Simões, *TACO: Trash Annotations in Context for Litter Detection*, arXiv:2003.06975, 2020.

TACO has no clothes, and very few shoes, food-waste or battery boxes. The recommendation database
still covers those classes, so a later model trained with extra data gets advice for them straight away.

## Pipeline (notebook sections)

| # | Step | Notes |
|---|---|---|
| 0–3 | Settings, GPU, Drive folders, libraries, recommendation engine | Ultralytics 8.4.239 pinned |
| 4 | Restore the prepared dataset from Drive | After a disconnect: skip 5–12 |
| 5–6 | Download and verify TACO | about 1 min download, SHA-256 check |
| 7 | Inspect | Per-category counts, objects per image, sample boxes |
| 8 | Class mapping 60 → 24 | Asserts every class has a recommendation |
| 9 | Preprocessing | Corrupt-file check, EXIF orientation, resize to 1280 px, box clipping, MD5 + pHash duplicates |
| 10 | Split 70/15/15 | Near-duplicates stay in one split; rare classes are placed first |
| 11–12 | Statistics, `data.yaml`, dataset zip to Drive | |
| 13 | Ultralytics loader check | No training |
| 14 | Training: YOLO11s from COCO weights | 100 epochs, early stopping 20, resumes from `last.pt` |
| 15–17 | Curves, test-set metrics (P, R, F1, mAP50, mAP50-95, per class), sample predictions | |
| 18 | Save `best.pt` to Drive (never overwrites) and export ONNX for the website | |
| 19–21 | Colab interface (upload, confidence slider, Detect) and a demo | |
| 22 | Summary, limitations, improvements | |

## What has been checked (without training)

These ran on Colab (Python 3.13, PyTorch 2.14, Ultralytics 8.4.239):

- **Sections 0–13 end to end.**
  - 1,500 images downloaded with a matching SHA-256.
  - 1,499 kept, 1 exact duplicate removed, 7 boxes clipped, no size mismatches.
  - Split: train 1,053 / val 225 / test 221 images (3,299 / 784 / 699 boxes); the leakage check passed.
  - The Ultralytics loader reads all three splits.
- **The training arguments (Section 14),** validated with `ultralytics.cfg.get_cfg`.
- **Sections 16 and 18–19** with a stock COCO model in place of a trained one:
  - the metric fields and plot file names used in Section 16
  - the ONNX export (output `[1, 84, 8400]`)
  - the Colab interface
- **The website:** `tsc`, `eslint` and `next build` pass. In Chrome, a real ONNX model loaded in the
  browser, found the object, and drew the box in the right place. The counts and the recommendation
  panel show correctly.
- **The engine:** `py -m unittest discover recommendation_engine` (9 tests).

**Not checked yet: training itself, and the accuracy of the trained model.**

## Developer commands

```bash
# Rebuild the notebook after editing notebook_src/notebook.src or the engine files
python tools/build_notebook.py [path/to/TACO/annotations.json]

# Engine tests
python -m unittest discover recommendation_engine

# Website (Node.js 20.9 or newer)
cd frontend
npm install
npm run dev          # http://localhost:3000
npm run typecheck && npm run lint && npm run build
```

`npm run dev` and `npm run build` first run `scripts/sync-assets.mjs`. It copies the ONNX runtime into
`public/ort/` and `../recommendation_engine/recommendations.json` into `src/data/`.

## Limitations and next steps

Notebook Section 22 lists them in full. The main ones:

- TACO is small (1,500 photos), so rare classes will be weak.
- Most TACO photos come from Europe. Local photos (for example, Pakistani streets) will help.
- Small objects such as cigarette butts and pop tabs are hard to find at 640 px.

Ways to improve:

- Label more photos with CVAT, Label Studio or makesense.ai.
- Train at 832–960 px, or use the larger YOLO11m model.
