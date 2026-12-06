# Мультимедіа-системи — лабораторні роботи

Ткач Л. Я., ПЗПІ-23-5, ХНУРЕ, 2026.

| ЛР | Тема | Звіт |
|---|---|---|
| 1 | Обробка звукової інформації програмними засобами | [lr1/report](lr1/report) |
| 2 | Основи комп'ютерного зору: виявлення об'єктів на зображеннях та у відео | [lr2/report](lr2/report) |

## ЛР1
- `lr1/process.sh` — обробка аудіо (FFmpeg): очищення, редагування, врізка, фонова музика, цикл, розбиття на доріжки.
- `lr1/report/build_report.py` — збірка звіту DOCX/PDF бібліотекою [zvit](https://github.com/LeoTkach/zvit) >= 0.3.
- `lr1/output/LR1_final.mp3` — підсумковий файл для здачі.

Фонова музика (`lr1/input/vivaldi_spring.flac`) не входить у репозиторій — береться з матеріалів курсу (Google Диск, ПЗ №2).

## ЛР2
- `lr2/01_classify.py`, `02_detect_image.py`, `03_detect_video.py` - класифікація (ResNet50), виявлення на фото і у відео (YOLOv3), ImageAI 3.0.3.
- `lr2/make_figures.py` - рисунки, `lr2/report/build_report.py` - звіт.

Запуск:
```bash
cd lr2
uv venv -p 3.12 .venv && VIRTUAL_ENV=.venv uv pip install imageai torch torchvision opencv-python-headless matplotlib git+https://github.com/LeoTkach/zvit.git
mkdir -p models && cd models
for f in yolov3.pt tiny-yolov3.pt retinanet_resnet50_fpn_coco-eeacb38b.pth; do curl -LO https://github.com/OlafenwaMoses/ImageAI/releases/download/3.0.0-pretrained/$f; done
curl -LO https://download.pytorch.org/models/resnet50-0676ba61.pth
```
