"""Рисунки для звіту: колажі результатів і графік об'єктів у відео."""

import json
import subprocess
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
IMG = ROOT / "output/images"
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)
FONT = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 22)


def collage(paths, labels, out, height=420):
    ims = [Image.open(p).convert("RGB") for p in paths]
    ims = [im.resize((int(im.width * height / im.height), height)) for im in ims]
    pad, top = 12, 34 if labels else 0
    w = sum(im.width for im in ims) + pad * (len(ims) - 1)
    sheet = Image.new("RGB", (w, height + top), "white")
    draw = ImageDraw.Draw(sheet)
    x = 0
    for im, label in zip(ims, labels or [""] * len(ims)):
        sheet.paste(im, (x, top))
        if label:
            draw.text((x + 4, 4), label, fill="black", font=FONT)
        x += im.width + pad
    sheet.save(FIG / out, quality=92)


collage([ROOT / f"input/{n}" for n in ("cats.jpg", "bicycle.jpg", "kitchen.jpg")],
        ["cats.jpg", "bicycle.jpg", "kitchen.jpg"], "classify_inputs.jpg")
for name in ("living_room", "street", "kitchen", "bicycle"):
    Image.open(IMG / f"{name}_yolo_50.jpg").save(FIG / f"detect_{name}.jpg", quality=92)
collage([IMG / "bicycle_yolo_50.jpg", IMG / "bicycle_yolo_95.jpg"], ["поріг 50 %", "поріг 95 %"], "threshold_bicycle.jpg")
collage([IMG / "street_yolo_50.jpg", IMG / "street_person_only.jpg"], ["усі класи", "лише person"], "custom_street.jpg")
collage([IMG / f"living_room_{m}.jpg" for m in ("TinyYOLOv3", "YOLOv3", "RetinaNet")],
        ["TinyYOLOv3", "YOLOv3", "RetinaNet"], "models_living_room.jpg", height=300)

# кадри з обробленого відео
video = ROOT / "output/street_detected.mp4"
frames = []
for i, sec in enumerate((4, 18, 48.4)):
    out = ROOT / f"output/frame_{i}.jpg"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(sec), "-i", str(video), "-frames:v", "1", str(out)], check=True)
    frames.append(out)
collage(frames, [f"{s} с" for s in (4, 18, 48.4)], "video_frames.jpg", height=260)

# кількість об'єктів по кадрах
log = json.loads((ROOT / "output/video.json").read_text())
classes = ["person", "car", "bicycle"]
x = [f["frame"] for f in log["frames"]]
plt.rcParams.update({"font.size": 13})
fig, ax = plt.subplots(figsize=(9, 3.6), dpi=150)
for cls, color in zip(classes, ("#2b6cb0", "#c05621", "#2f855a")):
    ax.step(x, [f["counts"].get(cls, 0) for f in log["frames"]], where="mid", label=cls, color=color, lw=1.2)
other = [f["n"] - sum(f["counts"].get(c, 0) for c in classes) for f in log["frames"]]
ax.step(x, other, where="mid", label="інші (хибні)", color="#999999", lw=1)
ax.set_xlabel("номер кадру (12 кадрів/с)")
ax.set_ylabel("об'єктів у кадрі")
ax.set_yticks([0, 1, 2, 3])
ax.legend(ncol=4, loc="upper left", frameon=False)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(FIG / "video_counts.png")
print(sorted(p.name for p in FIG.iterdir()))
