"""Програма 2: виявлення об'єктів на фото (YOLOv3, COCO-80)."""

import json
import time
from collections import Counter
from pathlib import Path

from imageai.Detection import ObjectDetection

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output/images"
OUT.mkdir(parents=True, exist_ok=True)
IMAGES = ["living_room.jpg", "street.jpg", "kitchen.jpg", "bicycle.jpg"]
THRESHOLDS = [30, 50, 70, 90, 95]
MODELS = {
    "TinyYOLOv3": ("setModelTypeAsTinyYOLOv3", "tiny-yolov3.pt"),
    "YOLOv3": ("setModelTypeAsYOLOv3", "yolov3.pt"),
    "RetinaNet": ("setModelTypeAsRetinaNet", "retinanet_resnet50_fpn_coco-eeacb38b.pth"),
}


def load(model_name):
    setter, weights = MODELS[model_name]
    det = ObjectDetection()
    getattr(det, setter)()
    det.setModelPath(str(ROOT / "models" / weights))
    det.loadModel()
    return det


def run(det, image, threshold, out_name=None, **kw):
    t0 = time.perf_counter()
    found = det.detectObjectsFromImage(
        input_image=str(ROOT / "input" / image),
        output_image_path=str(OUT / out_name) if out_name else None,
        output_type="file" if out_name else "array",
        minimum_percentage_probability=threshold,
        **kw,
    )
    if not out_name:
        found = found[1]
    return found, time.perf_counter() - t0


results = {"yolo": {}, "models": {}, "custom": {}}

# 1. YOLOv3 з різними порогами minimum_percentage_probability
yolo = load("YOLOv3")
for image in IMAGES:
    results["yolo"][image] = {}
    for thr in THRESHOLDS:
        found, dt = run(yolo, image, thr, f"{Path(image).stem}_yolo_{thr}.jpg")
        counts = Counter(o["name"] for o in found)
        results["yolo"][image][thr] = {"n": len(found), "time": dt, "counts": dict(counts)}
        print(f"{image} поріг {thr}%: {len(found)} об'єктів, {dt:.2f} с")
        if thr == 50:
            for o in found:
                print(f"   {o['name']:<14} {o['percentage_probability']:6.2f}  {o['box_points']}")

# 2. Тільки люди (CustomObjects)
only_people = yolo.CustomObjects(person=True)
found, _ = run(yolo, "street.jpg", 50, "street_person_only.jpg", custom_objects=only_people)
results["custom"] = {"image": "street.jpg", "n": len(found), "names": sorted({o["name"] for o in found})}
print(f"street.jpg, лише person: {len(found)}")

# 3. Швидкість і точність різних моделей (замість detection_speed з ImageAI 2.x)
for model_name in MODELS:
    det = yolo if model_name == "YOLOv3" else load(model_name)
    run(det, "living_room.jpg", 50)  # прогрів
    times, totals = [], 0
    for image in IMAGES:
        found, dt = run(det, image, 50, f"{Path(image).stem}_{model_name}.jpg")
        times.append(dt)
        totals += len(found)
    results["models"][model_name] = {"avg_time": sum(times) / len(times), "objects": totals}
    print(f"{model_name}: {sum(times) / len(times):.2f} с/фото, {totals} об'єктів на 4 фото")

(ROOT / "output/detect.json").write_text(json.dumps(results, ensure_ascii=False, indent=1))
