# 📄 PDF-QA-App  

A full-stack web application that allows users to upload PDFs and ask questions from them using Natural Language Processing (NLP).  

The project is built with:
- **Frontend** → React + TailwindCSS  
- **Backend** → FastAPI (Python)  
- **Database/Storage** → Local (can be extended to cloud)  

---

## 🚀 Features  
- Upload PDFs directly from the UI  
- Extracts text and processes it for Q&A  
- Ask natural language questions about the document  
- Real-time answers from the backend  
- Simple and intuitive dashboard  

---

## 🛠️ Tech Stack  

**Frontend:**  
- React.js  
- TailwindCSS  
- Axios (API calls)  

**Backend:**  
- FastAPI (Python)  
- PyPDF2 / pdfplumber (PDF processing)  
- Transformers (for Q&A models)  
- Uvicorn (server)  

---

## 📂 Project Structure  

pdf-qa-app/
│── backend/
│ ├── app/
│ │ ├── main.py # FastAPI entrypoint
│ │ ├── qa_core.py # Q&A logic
│ ├── requirements.txt
│ └── uploads/ # PDF storage

│── frontend/
│ ├── src/
│ │ ├── components/ # React components
│ │ ├── pages/ # App pages
│ │ ├── App.js
│ │ └── index.js
│ ├── package.json
│ └── public/

│── .gitignore
│── README.md

Backend Setup
cd backend
python -m venv venv
venv\Scripts\activate   # Windows
source venv/bin/activate # Mac/Linux

pip install -r requirements.txt
uvicorn app.main:app --reload

Frontend Setup
cd frontend
npm install
npm start
