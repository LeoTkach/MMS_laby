"""Програма 1: класифікація зображень (ResNet50, ImageNet-1000)."""

import json
import time
from pathlib import Path

from imageai.Classification import ImageClassification

ROOT = Path(__file__).resolve().parent
IMAGES = ["cats.jpg", "bicycle.jpg", "kitchen.jpg"]

model = ImageClassification()
model.setModelTypeAsResNet50()
model.setModelPath(str(ROOT / "models/resnet50-0676ba61.pth"))
model.loadModel()

results = {}
for name in IMAGES:
    t0 = time.perf_counter()
    labels, probs = model.classifyImage(str(ROOT / "input" / name), result_count=5)
    dt = time.perf_counter() - t0
    print(f"\n{name} ({dt:.2f} с)")
    for label, prob in zip(labels, probs):
        print(f"  {label:<25} {prob:6.2f} %")
    results[name] = {"time": dt, "top5": [[l, round(float(p), 2)] for l, p in zip(labels, probs)]}

(ROOT / "output").mkdir(exist_ok=True)
(ROOT / "output/classify.json").write_text(json.dumps(results, ensure_ascii=False, indent=1))
