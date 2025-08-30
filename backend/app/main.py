from fastapi import FastAPI, UploadFile, Form, File
from fastapi.middleware.cors import CORSMiddleware
import shutil
import os

from app.qa_core import answer_question


app = FastAPI()

# ✅ Allow frontend (React) to call backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# 🟢 Store latest uploaded file path in memory (simple version)
latest_file_path = None


@app.get("/")
def home():
    return {"message": "Backend is running!"}


# 1️⃣ Upload PDF
@app.post("/upload_pdf")
async def upload_pdf(file: UploadFile = File(...)):
    global latest_file_path
    file_path = os.path.join(UPLOAD_DIR, file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    latest_file_path = file_path  # store path for later use
    return {"message": f"{file.filename} uploaded successfully!"}


@app.post("/ask_question")
async def ask_question(question: str = Form(...)):
    global latest_file_path
    if not latest_file_path:
        return {"error": "No PDF uploaded yet!"}

    print("📂 Using file:", latest_file_path)
    print("❓ Question received:", question)

    answers = answer_question(latest_file_path, question)

    # ✅ Debug print
    print("✅ Answers found:", answers)

    return {"answers": answers}

