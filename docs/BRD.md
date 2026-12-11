# Business Requirements Document (BRD)

**Project:** DocSort, an AI-Powered Document Classification System
**Prepared by:** Vanshika

## 1. Purpose
Sorting uploaded identity and academic documents by hand is slow and error-prone. DocSort identifies the document type automatically and shows how confident it is.

## 2. Objectives
- Upload a document and classify it as Aadhaar Card, PAN Card or Marksheet.
- Show a confidence score.
- Provide a FastAPI backend with Swagger documentation.
- Provide a simple, user-friendly web interface.

## 3. Scope
**In scope:** user accounts, PNG/JPG/PDF upload, classification, history, label correction and deletion.

**Out of scope:** checking whether a document is genuine, extracting personal details for use, non-English text and mobile apps.

## 4. Users
- **End user:** uploads documents and reviews results.
- **Evaluator or developer:** reviews the APIs, model information and code.

## 5. Functional requirements
| ID | Requirement |
|---|---|
| FR1 | Register and log in (JWT authentication) |
| FR2 | Upload a PNG, JPG or PDF up to 5 MB |
| FR3 | Predict the document type with a confidence score |
| FR4 | Mark unsupported or low-confidence documents as Unknown |
| FR5 | View, correct and delete document history |
| FR6 | Health Check and Model Info APIs |
| FR7 | Swagger documentation at `/docs` |

## 6. Non-functional requirements
- Delete uploaded files after a prediction attempt; do not store extracted text.
- Store passwords only as salted hashes.
- Users can access only their own records.
- The interface works on desktop and mobile screen widths.

## 7. Technology
React, FastAPI (Python), SQLite, Tesseract OCR, scikit-learn.

## 8. Success criteria
- All three document types can be uploaded and classified.
- Required APIs work and appear in Swagger.
- Model choice is compared with alternatives and justified.

## 9. Assumptions and risks
- Only synthetic data is used, so real-world accuracy is not yet known.
- Blurred or rotated images may be classified wrongly.
- Real identity documents must never be uploaded to GitHub.

## 10. Timeline
| Week | Deliverable |
|---|---|
| 1 | Requirement analysis, ER diagram, API documentation, backend boilerplate |
| 2 | UI components, authentication, CRUD APIs, database |
| 3 | Frontend and backend integration, state management |
| 4 | Testing, bug fixes, UI polish, final report |
| 5 | Final assessment and submission |
