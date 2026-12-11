"""OCR + TF-IDF + classifier."""
import io, re
from pathlib import Path
import joblib, pytesseract, pypdfium2
from PIL import Image, ImageOps

MODEL_PATH = Path(__file__).with_name("model.joblib")
if Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe").exists():
    pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
THRESHOLD = 0.5

def clean(text):
    # Replace digit patterns with tokens so the model learns formats, not numbers
    t = re.sub(r"\b\d{4}\s\d{4}\s\d{4}\b", " aadhaarnum ", text)
    t = re.sub(r"\b[A-Z]{5}\d{4}[A-Z]\b", " pannum ", t)
    return re.sub(r"\d+", " num ", t.lower())

def extract_text(data: bytes, filename: str) -> str:
    if filename.lower().endswith(".pdf"):
        img = pypdfium2.PdfDocument(data)[0].render(scale=2.5).to_pil()
    else:
        img = ImageOps.exif_transpose(Image.open(io.BytesIO(data)))
    return pytesseract.image_to_string(ImageOps.grayscale(img))

_model = None
def classify(text):
    global _model
    _model = _model or joblib.load(MODEL_PATH)
    if len(text.strip()) < 15:
        return "Unknown", 0.0, {}
    probs = _model.predict_proba([clean(text)])[0]
    scores = {c: round(float(p), 4) for c, p in zip(_model.classes_, probs)}
    label = max(scores, key=scores.get)
    conf = scores[label]
    return (label if conf >= THRESHOLD and label != "Other" else "Unknown"), conf, scores
