import hashlib, hmac, json, os, secrets, uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
import jwt
from fastapi import FastAPI, Depends, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel, Field
from sqlalchemy import create_engine, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session
import ml

SECRET = os.getenv("JWT_SECRET") or secrets.token_hex(32)
UPLOADS = Path(__file__).with_name("uploads"); UPLOADS.mkdir(exist_ok=True)
engine = create_engine(os.getenv("DATABASE_URL", "sqlite:///app.db"), connect_args={"check_same_thread": False})

class Base(DeclarativeBase): pass
class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str]
class Document(Base):
    __tablename__ = "documents"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    filename: Mapped[str]
    stored_name: Mapped[str | None]
    label: Mapped[str | None]
    confidence: Mapped[float | None]
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))
Base.metadata.create_all(engine)

app = FastAPI(title="Document Classification API", version="1.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_methods=["*"], allow_headers=["*"])
oauth = OAuth2PasswordBearer(tokenUrl="auth/login")

def db():
    with Session(engine) as s:
        yield s

def hash_pw(pw, salt=None):
    salt = salt or secrets.token_hex(16)
    return salt + "$" + hashlib.pbkdf2_hmac("sha256", pw.encode(), salt.encode(), 600_000).hex()

def current_user(token: str = Depends(oauth), s: Session = Depends(db)):
    try:
        user = s.get(User, int(jwt.decode(token, SECRET, algorithms=["HS256"])["sub"]))
    except (jwt.PyJWTError, KeyError, ValueError):
        user = None
    if not user:
        raise HTTPException(401, "Please log in again")
    return user

def owned(doc_id: int, user=Depends(current_user), s: Session = Depends(db)):
    doc = s.get(Document, doc_id)
    if not doc or doc.user_id != user.id:
        raise HTTPException(404, "Document not found")
    return doc

def out(d):
    return {"id": d.id, "filename": d.filename, "label": d.label, "confidence": d.confidence, "created_at": d.created_at}

def remove_file(doc):
    if doc.stored_name:
        (UPLOADS / doc.stored_name).unlink(missing_ok=True)
        doc.stored_name = None

class Register(BaseModel):
    email: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(min_length=8)
class Correction(BaseModel):
    label: str = Field(pattern="^(Aadhaar|PAN|Marksheet|Unknown)$")

@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": ml.MODEL_PATH.exists()}

@app.get("/model-info")
def model_info():
    p = ml.MODEL_PATH.with_name("metrics.json")
    if not p.exists():
        raise HTTPException(503, "Run train.py first")
    return {**json.loads(p.read_text()), "confidence_threshold": ml.THRESHOLD, "ocr": "Tesseract"}

@app.post("/auth/register", status_code=201)
def register(body: Register, s: Session = Depends(db)):
    if s.query(User).filter_by(email=body.email.lower()).first():
        raise HTTPException(409, "Email already registered")
    s.add(User(email=body.email.lower(), password_hash=hash_pw(body.password))); s.commit()
    return {"message": "Account created"}

@app.post("/auth/login")
def login(f: OAuth2PasswordRequestForm = Depends(), s: Session = Depends(db)):
    u = s.query(User).filter_by(email=f.username.lower()).first()
    if not u or not hmac.compare_digest(hash_pw(f.password, u.password_hash.split("$")[0]), u.password_hash):
        raise HTTPException(401, "Wrong email or password")
    exp = datetime.now(timezone.utc) + timedelta(hours=2)
    return {"access_token": jwt.encode({"sub": str(u.id), "exp": exp}, SECRET, "HS256"), "token_type": "bearer"}

@app.post("/upload", status_code=201)
def upload(file: UploadFile, user=Depends(current_user), s: Session = Depends(db)):
    ext = Path(file.filename or "").suffix.lower()
    if ext not in {".png", ".jpg", ".jpeg", ".pdf"}:
        raise HTTPException(415, "Upload a PNG, JPG or PDF")
    data = file.file.read(5 * 1024 * 1024 + 1)
    if len(data) > 5 * 1024 * 1024:
        raise HTTPException(413, "File must be under 5 MB")
    name = uuid.uuid4().hex + ext
    (UPLOADS / name).write_bytes(data)
    doc = Document(user_id=user.id, filename=file.filename, stored_name=name)
    s.add(doc); s.commit()
    return out(doc)

@app.post("/predict/{doc_id}")
def predict(doc: Document = Depends(owned), s: Session = Depends(db)):
    doc = s.merge(doc)
    if not doc.stored_name:
        raise HTTPException(409, "Already classified. Upload the file again")
    if not ml.MODEL_PATH.exists():
        raise HTTPException(503, "Run train.py first")
    try:
        text = ml.extract_text((UPLOADS / doc.stored_name).read_bytes(), doc.stored_name)
        doc.label, doc.confidence, scores = ml.classify(text)
    except Exception:
        raise HTTPException(422, "Could not read this file")
    finally:
        remove_file(doc); s.commit()   # identity documents are never retained
    return {**out(doc), "scores": scores}

@app.get("/documents")
def list_documents(user=Depends(current_user), s: Session = Depends(db)):
    return [out(d) for d in s.query(Document).filter_by(user_id=user.id).order_by(Document.id.desc())]

@app.get("/documents/{doc_id}")
def get_document(doc: Document = Depends(owned)):
    return out(doc)

@app.patch("/documents/{doc_id}")
def correct(body: Correction, doc: Document = Depends(owned), s: Session = Depends(db)):
    doc = s.merge(doc); doc.label = body.label; s.commit()
    return out(doc)

@app.delete("/documents/{doc_id}", status_code=204)
def delete(doc: Document = Depends(owned), s: Session = Depends(db)):
    doc = s.merge(doc); remove_file(doc); s.delete(doc); s.commit()
