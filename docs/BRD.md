# Business Requirements Document

## DocSort: AI-Powered Document Classification System

*Aadhaar Card, PAN Card and Marksheet Identification*

## 1. Document Control

| Field | Details |
|---|---|
| Document Title | Business Requirements Document: DocSort, AI-Powered Document Classification System |
| Document Version | 1.0 |
| Status | Final |
| Prepared By | Vanshika Dhaka |
| Date | December 20, 2026 |
| Intended Audience | Project mentors and evaluators, developers, testers |

### Revision History

| Version | Date | Author | Description |
|---|---|---|---|
| 1.0 | 2026-12-20 | Vanshika Dhaka | Business requirements, modules, technology stack, database design and acceptance criteria |

## 2. Executive Summary

DocSort is a full-stack web application that identifies the type of an uploaded document as an Aadhaar Card, a PAN Card or a Marksheet, and reports a confidence score for the result. Documents that match none of these types, or that the system cannot classify with enough confidence, are reported as Unknown.

The system combines optical character recognition (OCR) with a supervised machine learning text classifier. Text is extracted from the uploaded image or PDF using Tesseract OCR, converted into numerical features using TF-IDF, and classified using Logistic Regression, which provides the probability used as the confidence score.

The solution consists of a React frontend, a FastAPI backend with JSON Web Token (JWT) authentication, and a SQLite database that records results. Identity documents are sensitive, so uploaded files are deleted after each classification attempt and the extracted text is not stored.

## 3. Business Background and Problem Statement

| Current problem | Impact | How DocSort addresses it |
|---|---|---|
| Manual sorting of submitted documents | Slow and inconsistent when many Aadhaar, PAN and marksheet files are received. | Classifies each upload automatically and returns the result within the application. |
| No indication of reliability | Staff cannot tell which automated results need a second check. | Returns a confidence score, with per-class scores, and marks low-confidence results as Unknown. |
| Sensitivity of identity data | Retaining identity images and extracted text increases the risk of misuse. | Deletes the uploaded file after prediction and stores only the file name, label, confidence and time. |
| Mistakes in automated results | A wrong label can mislead later processing. | Allows users to correct the label in their history. |

## 4. Project Scope

- User registration and login with JWT authentication
- Upload of PNG, JPG and PDF files up to 5 MB
- Text extraction, classification and confidence score for Aadhaar, PAN and Marksheet documents
- History of results with label correction and deletion
- Health Check and Model Info APIs, with Swagger documentation
- Comparison of the chosen model with alternatives

## 5. Stakeholders and Access Control

### 5.1 Stakeholders

- **End User:** registers, logs in, uploads documents and reviews, corrects or deletes results.
- **Guest:** unauthenticated visitor who can view only the health and model information endpoints and the API documentation.
- **Reviewer / Evaluator:** examines the application, APIs, model selection and documentation.
- **Developer:** maintains the code, retrains the model and runs the tests.

### 5.2 Permission Matrix

| Action | Guest | Authenticated user |
|---|---|---|
| View health status and model information | Yes | Yes |
| View Swagger documentation | Yes | Yes |
| Register and log in | Yes | Yes |
| Upload a document and request a prediction | No | Yes |
| View own document history | No | Yes |
| Correct or delete own results | No | Yes |
| View or change another user's results | No | No |

## 6. Functional Requirements

### Module A: Authentication and User Management

| ID | Requirement | Acceptance criteria |
|---|---|---|
| FR-01 | A user can register with an email address and a password of at least 8 characters. | Passwords are stored only as salted hashes. A duplicate email returns 409 Conflict. |
| FR-02 | A registered user can log in and receive an access token. | A JWT valid for 2 hours is returned. Wrong credentials return 401. |
| FR-03 | Protected endpoints accept only a valid token. | A missing, invalid or expired token returns 401 Unauthorized. |

### Module B: Document Upload

| ID | Requirement | Acceptance criteria |
|---|---|---|
| FR-04 | An authenticated user can upload a PNG, JPG, JPEG or PDF file. | Other types return 415. Files over 5 MB return 413. A document record is created and its id is returned. |
| FR-05 | Uploaded files are held temporarily under a random name. | The original file name is kept only as a label in the database. |

### Module C: Text Extraction (OCR)

| ID | Requirement | Acceptance criteria |
|---|---|---|
| FR-06 | The system extracts text from the uploaded file using Tesseract OCR. | For a PDF, the first page is converted to an image. Photos are rotated using camera information and converted to grayscale. |
| FR-07 | Documents yielding almost no text are not classified. | Fewer than 15 characters returns Unknown with a confidence of 0. |

### Module D: Classification and Confidence

| ID | Requirement | Acceptance criteria |
|---|---|---|
| FR-08 | The system classifies a document as Aadhaar, PAN, Marksheet or Other. | Prediction returns the label, confidence and scores for every class. |
| FR-09 | A confidence score is produced for every prediction. | The score is the highest class probability from the model, between 0 and 1. |
| FR-10 | Low-confidence and unsupported documents are reported as Unknown. | A confidence below 0.5, or a predicted class of Other, returns Unknown. |
| FR-11 | A document can be classified only once. | A repeated request returns 409 Conflict, because the file has been deleted. |

### Module E: History and Result Management

| ID | Requirement | Acceptance criteria |
|---|---|---|
| FR-12 | A user can list their documents, newest first. | Only the user's own records are returned. |
| FR-13 | A user can view one document record. | Another user's record returns 404 Not Found. |
| FR-14 | A user can correct the label of a result. | Accepted values are Aadhaar, PAN, Marksheet and Unknown. |
| FR-15 | A user can delete a document record. | The record is removed and later requests for it return 404. |

### Module F: Privacy and Data Handling

| ID | Requirement | Acceptance criteria |
|---|---|---|
| FR-16 | Uploaded files are deleted after a prediction attempt, whether it succeeds or fails. | No file remains on the server. The extracted text is never stored. |

### Module G: System and Model Information

| ID | Requirement | Acceptance criteria |
|---|---|---|
| FR-17 | A Health Check endpoint reports service status. | Returns the status and whether the model file is loaded. |
| FR-18 | A Model Info endpoint reports the trained model. | Returns the model name, features, classes, evaluation scores, confidence threshold and OCR engine. |
| FR-19 | API documentation is available through Swagger. | Available at /docs without logging in. |

### Module H: Web Interface

| ID | Requirement | Acceptance criteria |
|---|---|---|
| FR-20 | A login and registration screen is provided. | Error messages are shown for invalid details. |
| FR-21 | A user can choose or drag and drop a file and see the result. | The label and a score bar for each class are displayed. |
| FR-22 | A history list with correction and delete controls is provided. | Changes appear without reloading the page. |
| FR-23 | An expired session returns the user to login. | A 401 response clears the stored token. |

## 7. Non-Functional Requirements

| ID | Category | Requirement |
|---|---|---|
| NFR-01 | Privacy | Uploaded files are deleted after a prediction attempt. Extracted text is not stored. |
| NFR-02 | Security | Passwords are hashed with PBKDF2-HMAC-SHA256 with a random salt. Tokens are signed with HS256 and expire after 2 hours. Users can access only their own records. |
| NFR-03 | Performance | Classification of a single document should complete within 10 seconds on a standard laptop (design target). |
| NFR-04 | Usability | Labelled form fields, visible keyboard focus, error messages announced to assistive technology, and a layout that adapts to narrow screens. |
| NFR-05 | Validation | File type, file size, email format, password length and label values are validated on the server. |
| NFR-06 | Maintainability | Code is separated into the API, machine learning and training modules, with automated tests for the main workflow. |
| NFR-07 | Portability | Runs locally on Windows, macOS or Linux with Python, Node.js and Tesseract installed. |

## 8. System Architecture and Technology Stack

### 8.1 Architecture

The React application communicates with the FastAPI backend using JSON over HTTP. The backend handles authentication, stores records in SQLite, and passes uploaded files to the OCR module and then the classifier.

```mermaid
flowchart LR
  A["Web Browser<br/>React 18 + Vite"] -->|JSON| B["FastAPI Backend<br/>JWT auth, REST APIs"]
  B --> C["OCR Module<br/>Tesseract + Pillow + pypdfium2"]
  B --> D["Classifier<br/>TF-IDF + Logistic Regression"]
  B --> E[("SQLite Database<br/>users, documents")]
  B --> F["Temporary File Store<br/>deleted after prediction"]
```

*Figure 1: High-level system architecture*

### 8.2 Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | React 18, Vite, JavaScript, CSS | Single-page user interface. |
| Frontend state | React Context and Hooks | Shares the login token and API access across components. |
| Frontend API access | Fetch API | Calls the backend and handles errors. |
| Backend | Python, FastAPI, Uvicorn, Pydantic | REST APIs, validation and automatic Swagger documentation. |
| Authentication | PyJWT, PBKDF2-HMAC-SHA256 | Signed access tokens and salted password hashes. |
| Database | SQLite, SQLAlchemy | Stores users and document results. |
| OCR | Tesseract, pytesseract, Pillow, pypdfium2 | Reads text from images and from the first page of a PDF. |
| Machine learning | scikit-learn, joblib | TF-IDF features, Logistic Regression classifier and model storage. |
| Testing | pytest, HTTPX (FastAPI TestClient) | Automated API tests. |
| Tools | Visual Studio Code, Git, GitHub | Development and version control. |

### 8.3 Machine Learning Approach

- **Data:** synthetic labelled text samples are generated for four classes (Aadhaar, PAN, Marksheet, Other), with noise added to imitate OCR errors. Real identity documents are not used because they contain sensitive personal information.
- **Features:** character 3 to 5 gram TF-IDF. Identity-number formats are replaced with fixed tokens so that the model learns the format and not particular numbers.
- **Model selection:** Logistic Regression was compared with Multinomial Naive Bayes, SVM and Random Forest, and was chosen because it gave the highest macro F1 on the test set, provides probabilities for the confidence score and is simple to explain.

| Model | Macro F1 (noisy synthetic test set) |
|---|---|
| Logistic Regression (selected) | 0.9875 |
| Multinomial Naive Bayes | 0.9824 |
| SVM (RBF) | 0.9777 |
| Random Forest | 0.9582 |

Convolutional neural networks and layout-based models were considered but not tested, because they need many labelled real document images and more computing power.

## 9. Database Design

```mermaid
erDiagram
  USERS ||--o{ DOCUMENTS : owns
  USERS {
    int id PK
    string email UK
    string password_hash
  }
  DOCUMENTS {
    int id PK
    int user_id FK
    string filename
    string stored_name
    string label
    float confidence
    datetime created_at
  }
```

*Figure 2: Entity-relationship diagram*

| Table | Column | Type | Notes |
|---|---|---|---|
| users | id | Integer | Primary key |
| users | email | Text | Unique, stored in lower case |
| users | password_hash | Text | Salt and PBKDF2 hash |
| documents | id | Integer | Primary key |
| documents | user_id | Integer | Foreign key to users.id |
| documents | filename | Text | Original name, as a label only |
| documents | stored_name | Text | Temporary file name, cleared after prediction |
| documents | label | Text | Aadhaar, PAN, Marksheet or Unknown |
| documents | confidence | Float | Between 0 and 1 |
| documents | created_at | Date and time | Set on upload |

## 10. Acceptance Criteria

- A user can register, log in and upload a PNG, JPG or PDF document.
- Aadhaar, PAN and Marksheet documents are classified with a label and confidence score, and unsupported documents are reported as Unknown.
- The Upload, Predict, Health Check and Model Info APIs work and appear in Swagger at /docs.
- Users can view, correct and delete only their own results.
- Uploaded files are removed after prediction and extracted text is not stored.
- The model choice is justified and compared with alternatives.
- Automated backend tests pass and the frontend builds successfully.
- The source code, this document and the project report are available in the GitHub repository.
