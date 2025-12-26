# catalog/yolo_detector.py
from ultralytics import YOLO
import os

# Path to your weights. Put your model file here (custom trained or a generic yolov8n.pt).
MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "models", "yolov8n.pt")
# If you have a custom model, set path accordingly:
# MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "models", "best.pt")

# lazy-load model
_model = None

def get_model():
    global _model
    if _model is None:
        # be tolerant: if file missing, try default yolov8n from ultralytics
        if os.path.exists(MODEL_PATH):
            _model = YOLO(MODEL_PATH)
        else:
            # fallback: try ultralytics default small model string if available
            _model = YOLO("best.pt")
    return _model

def detect_product_name(image_path, conf=0.3):
    """
    Runs YOLO inference on image_path and returns the top predicted class name (string) or None.
    Assumes the model's class names represent product names or codes you can map to DB entries.
    """
    model = get_model()
    results = model.predict(source=str(image_path), conf=conf, imgsz=640, max_det=5)
    # results is a list; take first result
    if not results:
        return None
    r = results[0]
    # parse boxes -> get top scoring detection
    if len(r.boxes) == 0:
        return None
    # each box has cls id and conf
    best = None
    best_conf = 0.0
    for box in r.boxes:
        # .cls is tensor; convert to float/int
        cls = int(box.cls.cpu().numpy()[0])
        conf_score = float(box.conf.cpu().numpy()[0])
        if conf_score > best_conf:
            best_conf = conf_score
            best = cls
    # map class id to class name
    try:
        name = r.names[best]
    except Exception:
        name = str(best)
    return name
