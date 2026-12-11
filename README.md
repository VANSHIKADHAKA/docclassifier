# DocSort: AI-Powered Document Classification
Classifies Aadhaar cards, PAN cards and marksheets, with a confidence score.
React + FastAPI + SQLite + Tesseract OCR + scikit-learn.

## Run
Needs Python 3.10+, Node 18+ and [Tesseract OCR](https://tesseract-ocr.github.io/tessdoc/Installation.html) on your PATH.

    cd backend
    pip install -r requirements.txt
    python train.py
    uvicorn main:app --reload        # Swagger: http://localhost:8000/docs

    cd frontend                      # second terminal
    npm install
    npm run dev                      # http://localhost:5173

Tests (after training): `cd backend && python -m pytest`

Set `JWT_SECRET` to keep logins valid across restarts.

See [docs/REPORT.md](docs/REPORT.md) for requirements, design, ER diagram, API and results.
