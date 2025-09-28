# api.py
import os
import shutil
from fastapi import FastAPI, Request, UploadFile, File, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from db.models import init_db, SessionLocal, Document
from processor.pipeline import process_document
from sqlalchemy.orm import Session
import smtplib
from email.message import EmailMessage

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)
init_db()

app = FastAPI(title="KMRL AI Document Hub Prototype")
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")
templates = Jinja2Templates(directory="templates")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Simple email notifier (configure .env or replace here)
SMTP_CONFIG = {
    "host": os.getenv("SMTP_HOST", "smtp.gmail.com"),
    "port": int(os.getenv("SMTP_PORT", 587)),
    "username": os.getenv("SMTP_USER", "pp0600310@gmail.com"),
    "password": os.getenv("SMTP_PASS", "mspyffqeulfhsgnd"),  # App password from Gmail
    "from_email": os.getenv("SMTP_FROM", "pp0600310@gmail.com"),
}


def send_email(to_email: str, subject: str, content: str):
    """Send email using configured SMTP server."""
    cfg = SMTP_CONFIG

    if not (cfg["host"] and cfg["username"] and cfg["password"]):
        print("⚠️ Email not configured properly. Skipping send.")
        return

    try:
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = cfg["from_email"]
        msg["To"] = to_email
        msg.set_content(content)

        with smtplib.SMTP(cfg["host"], cfg["port"]) as server:
            server.starttls()
            server.login(cfg["username"], cfg["password"])
            server.send_message(msg)
            print(f"✅ Email sent to {to_email}")

    except Exception as e:
        print(f"❌ Email send failed: {e}")


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    db = next(get_db())
    docs = db.query(Document).order_by(Document.uploaded_at.desc()).limit(10).all()
    return templates.TemplateResponse("index.html", {"request": request, "documents": docs})


@app.post("/upload/", response_class=HTMLResponse)
async def upload(
    request: Request,
    file: UploadFile = File(...),
    route_to: str = Form(None),
    uploader_email: str = Form(None)  # ✅ New field
):
    save_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(save_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    result = process_document(save_path)

    db = next(get_db())
    doc = Document(
        filename=file.filename,
        filepath=save_path,
        category=result["category"],
        summary=result["summary"],
        full_text=result["text"],
        dates=",".join(result["dates"]),
        amounts=",".join(result["amounts"]),
        invoices=",".join(result["invoices"]),
        status="PENDING",
        routed_to=route_to or result["category"],
        uploader_email=uploader_email  # ✅ Store email
    )
    db.add(doc)
    db.commit()

    return RedirectResponse(url="/", status_code=303)


@app.get("/inbox/{department}", response_class=HTMLResponse)
def inbox(request: Request, department: str):
    db = next(get_db())
    docs = db.query(Document).filter(Document.routed_to == department).order_by(Document.uploaded_at.desc()).all()
    return templates.TemplateResponse("inbox.html", {"request": request, "documents": docs, "department": department})


@app.get("/review/{doc_id}", response_class=HTMLResponse)
def review(request: Request, doc_id: int):
    db = next(get_db())
    doc = db.query(Document).filter(Document.id == doc_id).first()
    return templates.TemplateResponse("review.html", {"request": request, "doc": doc})


@app.post("/review/{doc_id}")
def review_post(doc_id: int, action: str = Form(...), comment: str = Form(None)):
    db = next(get_db())
    doc = db.query(Document).filter(Document.id == doc_id).first()
    if not doc:
        return {"error": "not found"}

    if action == "approve":
        doc.status = "APPROVED"
        db.commit()

        # ✅ Send email on approval
        if doc.uploader_email:
            send_email(
                doc.uploader_email,
                f"Your document '{doc.filename}' has been approved",
                f"Hello,\n\nYour document '{doc.filename}' has been approved.\n\nSummary:\n{doc.summary}\n\nRegards,\nKMRL AI Hub"
            )

    elif action == "reject":
        doc.status = "REJECTED"
        db.commit()

        # ✅ Send email on rejection
        if doc.uploader_email:
            send_email(
                doc.uploader_email,
                f"Your document '{doc.filename}' has been rejected",
                f"Hello,\n\nYour document '{doc.filename}' has been rejected.\n\nSummary:\n{doc.summary}\n\nRegards,\nKMRL AI Hub"
            )

    elif action == "forward":
        doc.routed_to = comment or doc.routed_to
        db.commit()

        # ✅ Send email on forward
        if doc.uploader_email:
            send_email(
                doc.uploader_email,
                f"Your document '{doc.filename}' has been forwarded",
                f"Hello,\n\nYour document '{doc.filename}' has been forwarded to {doc.routed_to}.\n\nSummary:\n{doc.summary}\n\nRegards,\nKMRL AI Hub"
            )

    return RedirectResponse(url=f"/review/{doc.id}", status_code=303)
