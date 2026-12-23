# Waste Detection and Recycling Recommendation System

Finds **every** piece of waste in a photo (multi-object detection with YOLO11), counts the objects per
class, and gives reuse, upcycling and industrial-recycling advice for each class.

- **Training and evaluation:** one Google Colab notebook (free T4 GPU), with all results saved to Google Drive.
- **Website:** Next.js. The model runs **inside the browser** (ONNX Runtime Web),
...skipping...
# Waste Detection and Recycling Recommendation System

Finds **every** piece of waste in a photo (multi-object detection with YOLO11), counts the objects per
class, and gives reuse, upcycling and industrial-recycling advice for each class.

- **Training and evaluation:** one Google Colab notebook (free T4 GPU), with all results saved to Google Drive.
- **Website:** Next.js. The model runs **inside the browser** (ONNX Runtime Web),
...skipping...
# Waste Detection and Recycling Recommendation System

Finds **every** piece of waste in a photo (multi-object detection with YOLO11), counts the objects per
class, and gives reuse, upcycling and industrial-recycling advice for each class.

- **Training and evaluation:** one Google Colab notebook (free T4 GPU), with all results saved to Google Drive.
- **Website:** Next.js. The model runs **inside the browser** (ONNX Runtime Web),:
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
 │ test-set evaluation ─► Colab interface (upload + slider)           │   │ resul: