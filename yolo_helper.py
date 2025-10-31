from ultralytics import YOLO
from PIL import Image
import sys
import os

chuaky = ['nhanbangiao_uncheck', 'bangiao_uncheck', 'it_uncheck']
daky = ['nhanbangiao_checked', 'bangiao_checked', 'it_checked']
count = 0

def count_signature(image_path: str, model_path: str):
    model = YOLO(model_path)

    # Run inference on the image
    results = model.predict(
        source=image_path,
        imgsz=640,
        conf=0.25,       # confidence threshold
        save=False,       # save annotated image
        device=0,        # use GPU 0 (use "cpu" if GPU too small)
    )

    count = 0
    for r in results:
      if r.boxes is None or len(r.boxes) == 0:
        continue

      boxes = r.boxes
      for i in range(len(boxes)):
        cls_id = int(boxes.cls[i].item())         # class index
        label = model.names[cls_id]               # class name
        if(label in chuaky): count -=1
        if(label in daky): count +=1

    return count

# if len(sys.argv) > 1:
#     arg = sys.argv[1]
#     if not arg.startswith("-") and os.path.exists(arg):
#         IMAGE_PATH = arg

# model = YOLO(MODEL_PATH)

# # Run inference on the image
# results = model.predict(
#     source=IMAGE_PATH,
#     imgsz=640,
#     conf=0.25,       # confidence threshold
#     save=True,       # save annotated image
#     device=0,        # use GPU 0 (use "cpu" if GPU too small)
# )

# for r in results:
#   print(f"\n🖼️  Image: {os.path.basename(r.path)}")
#   if r.boxes is None or len(r.boxes) == 0:
#     print("   ❌ No objects detected.")
#     continue

#   boxes = r.boxes
#   for i in range(len(boxes)):
#     cls_id = int(boxes.cls[i].item())         # class index
#     label = model.names[cls_id]               # class name
#     if(label in chuaky): count -=1
#     if(label in daky): count +=1

