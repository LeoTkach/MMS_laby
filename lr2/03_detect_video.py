"""Програма 3: виявлення об'єктів у відео (YOLOv3) з новим відеофайлом на виході."""

import json
import time
from collections import Counter
from pathlib import Path

from imageai.Detection import VideoObjectDetection

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"
log = {"frames": [], "seconds": []}


def per_frame(frame_number, objects, counts):
    log["frames"].append({"frame": frame_number, "n": len(objects), "counts": dict(counts)})
    print(f"кадр {frame_number:3d}: {len(objects):2d} об'єктів {dict(counts)}")


def per_second(second, frames_objects, frames_counts, average_counts):
    log["seconds"].append({"second": second, "avg": {k: round(v, 1) for k, v in average_counts.items()}})
    print(f"--- секунда {second}: у середньому {dict(average_counts)}")


det = VideoObjectDetection()
det.setModelTypeAsYOLOv3()
det.setModelPath(str(ROOT / "models/yolov3.pt"))
det.loadModel()

t0 = time.perf_counter()
det.detectObjectsFromVideo(
    input_file_path=str(ROOT / "input/street.mp4"),
    output_file_path=str(OUT / "street_detected"),
    frames_per_second=12,
    minimum_percentage_probability=40,
    per_frame_function=per_frame,
    per_second_function=per_second,
)
log["time"] = time.perf_counter() - t0
total = Counter()
for f in log["frames"]:
    total.update(f["counts"])
log["total"] = dict(total)
print(f"Готово за {log['time']:.1f} с, кадрів: {len(log['frames'])}")
(OUT / "video.json").write_text(json.dumps(log, ensure_ascii=False, indent=1))
