"""Train on synthetic OCR-like text (no real identity documents are used)."""
import io, json, random, string
import joblib
from PIL import Image, ImageDraw, ImageFont
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.metrics import f1_score
from ml import clean, extract_text, MODEL_PATH

NAMES = ["Asha Verma", "Rohan Gupta", "Meera Nair", "Imran Khan", "Divya Rao", "Karan Singh"]
d = lambda n: "".join(random.choices(string.digits, k=n))
u = lambda n: "".join(random.choices(string.ascii_uppercase, k=n))
date = lambda: f"{random.randint(1,28):02}/{random.randint(1,12):02}/{random.randint(1970,2008)}"

def sample(label):
    n = random.choice(NAMES)
    return {
        "Aadhaar": ["Government of India", "Unique Identification Authority of India", n,
                    f"DOB: {date()}", random.choice(["Male", "Female"]), f"{d(4)} {d(4)} {d(4)}", "Aadhaar - my identity"],
        "PAN": ["INCOME TAX DEPARTMENT", "GOVT. OF INDIA", "Permanent Account Number Card",
                f"{u(5)}{d(4)}{u(1)}", n, "Father's Name", random.choice(NAMES), "Date of Birth", date(), "Signature"],
        "Marksheet": [random.choice(["Central Board of Secondary Education", "State University"]), "Statement of Marks",
                      f"Roll No: {d(8)}", n, "Subject  Max Marks  Marks Obtained  Grade", f"Mathematics 100 {d(2)} A",
                      f"English 100 {d(2)} B", f"Total {d(3)}", "Result: PASS", "Controller of Examinations"],
        "Other": random.sample(["Tax Invoice", "Amount Due", "Electricity Bill", "Curriculum Vitae", "Work Experience",
                    "Government of India", "Boarding Pass", "Date of Birth", "Offer Letter", "Salary", "Meeting Agenda",
                    "Driving Licence", "Transport Department", "Bank Statement", "Account Number", n], 6),
    }[label]

def noisy(lines, drop, typo):
    kept = [l for l in lines if random.random() > drop] or lines[:2]
    return "\n".join("".join(random.choice(string.ascii_letters) if random.random() < typo else c for c in l) for l in kept)

LABELS = ["Aadhaar", "PAN", "Marksheet", "Other"]
def dataset(n, drop, typo):
    rows = [(clean(noisy(sample(l), drop, typo)), l) for l in LABELS for _ in range(n)]
    return zip(*rows)

def image_of(lines):
    img = Image.new("RGB", (1000, 80 + 55 * len(lines)), "white")
    draw = ImageDraw.Draw(img)
    for i, line in enumerate(lines):
        draw.text((40, 40 + 55 * i), line, fill="black", font=ImageFont.load_default(size=30))
    b = io.BytesIO(); img.save(b, "PNG")
    return b.getvalue()

if __name__ == "__main__":
    random.seed(42)
    X, y = dataset(300, .15, .03)
    Xt, yt = dataset(100, .45, .12)   # harder test set: more missing lines and OCR errors
    models = {"LogisticRegression": LogisticRegression(C=10, max_iter=1000), "NaiveBayes": MultinomialNB(),
              "RandomForest": RandomForestClassifier(random_state=42), "SVM": SVC(probability=True, random_state=42)}
    results, fitted = {}, {}
    for name, clf in models.items():
        p = make_pipeline(TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5)), clf).fit(X, y)
        results[name], fitted[name] = round(f1_score(yt, p.predict(Xt), average="macro"), 4), p
    chosen = "LogisticRegression"
    joblib.dump(fitted[chosen], MODEL_PATH)
    imgs = [(l, extract_text(image_of(sample(l)), "x.png")) for l in LABELS for _ in range(15)]
    ocr_acc = sum(fitted[chosen].predict([clean(t)])[0] == l for l, t in imgs) / len(imgs)
    metrics = {"model": chosen, "features": "TF-IDF char 3-5 grams", "classes": LABELS,
               "macro_f1_noisy_synthetic": results, "ocr_image_accuracy_synthetic": round(ocr_acc, 4)}
    MODEL_PATH.with_name("metrics.json").write_text(json.dumps(metrics, indent=2))
    print(json.dumps(metrics, indent=2))
