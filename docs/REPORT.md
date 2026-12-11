# Final Project Report: AI-Powered Document Classification System

## 1. Requirement analysis
- Users register, log in, upload a PNG/JPG/PDF (max 5 MB) and get a type and confidence score.
- Types: Aadhaar, PAN, Marksheet; anything else, or confidence below 0.5, is Unknown.
- Users can view, correct and delete their history.
- Non-functional: no retention of ID images or extracted text after prediction, hashed passwords, per-user access.

## 2. Architecture
```mermaid
flowchart LR
  A[React] -->|JWT, REST| B[FastAPI] --> C[Tesseract OCR] --> D[TF-IDF + Logistic Regression]
  B --> E[(SQLite)]
```

## 3. Database design
```mermaid
erDiagram
  USERS ||--o{ DOCUMENTS : owns
  USERS { int id PK
    string email UK
    string password_hash }
  DOCUMENTS { int id PK
    int user_id FK
    string filename
    string stored_name "temporary, cleared after predict"
    string label
    float confidence
    datetime created_at }
```

## 4. API
Protected routes need `Authorization: Bearer <token>`. Interactive docs are at `/docs`.

| Method | Path | Auth | Purpose |
|---|---|---|---|
| GET | /health | No | Service and model status |
| GET | /model-info | No | Model, classes, metrics, threshold |
| POST | /auth/register | No | JSON `email`, `password` (8+) |
| POST | /auth/login | No | Form `username`, `password`; returns JWT (2 h) |
| POST | /upload | Yes | Multipart `file`; returns document `id` |
| POST | /predict/{id} | Yes | `label`, `confidence`, `scores` |
| GET | /documents, /documents/{id} | Yes | Read |
| PATCH | /documents/{id} | Yes | Correct `label` |
| DELETE | /documents/{id} | Yes | Delete |

Errors: 401 auth, 404 not found, 409 duplicate or already classified, 413 too large, 415 wrong type, 422 invalid, 503 not trained.

## 5. Model selection
Pipeline: OCR, mask ID numbers as format tokens, character 3-5 gram TF-IDF (tolerates OCR spelling errors), classifier.

Data is **synthetic**, because real Aadhaar and PAN images are sensitive personal data. Training: 300 samples per class. Test: 100 per class with more missing lines and character errors.

| Model | Macro F1 (noisy synthetic) |
|---|---|
| Logistic Regression (chosen) | 0.9875 |
| Multinomial Naive Bayes | 0.9824 |
| SVM (RBF) | 0.9777 |
| Random Forest | 0.9582 |

End-to-end accuracy on 60 rendered synthetic images: 100%.

**Why Logistic Regression:** highest score here, native probabilities for the confidence value, small, fast on CPU and easy to explain. The margin over Naive Bayes is very small.

**Alternatives not benchmarked:** a CNN (e.g. MobileNet) or LayoutLM can use visual layout, but needs many labelled real images and more compute. Regex rules are simple but break when OCR misreads text and give no probability.

## 6. Limitations and future work
- These scores do not measure real-world accuracy: templates are simple and share a generator with the training data.
- English text only, first PDF page only; blurred or rotated photos may fail.
- It classifies documents; it does not verify that they are genuine.
- Next: evaluate on consented, masked real samples; add image preprocessing, Hindi OCR, rate limiting and HTTPS deployment.

## 7. Testing
5 pytest tests pass: public and protected routes, upload/predict/correct/delete for each of the three types, and file type rejection. The React production build succeeds. The UI still needs a manual browser check.

## 8. Timeline
| Week | Work |
|---|---|
| 1 | Requirements, ER diagram, API design, backend boilerplate |
| 2 | React components, JWT, CRUD, database, model training |
| 3 | Integration, state (React Context and hooks), API consumption |
| 4 | Tests, bug fixes, UI polish, report |
| 5 | Evaluation, document and GitHub submission |
