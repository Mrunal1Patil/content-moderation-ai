# Content Safety Dashboard

A full-stack project that collects posts, classifies them for toxic/hate content using an AI model, and displays results in a real-time React dashboard.

## 🚀 Features
- Collects posts from **Hacker News API** and manual input
- Uses **Hugging Face Toxic-BERT model** to label posts as:
  - **SAFE**
  - **RISK**
  - **HATE**
- Simple React dashboard with filters (label, source, search, sort)
- Real-time refresh every few seconds
- End-to-end demo of AI + backend + frontend

## 🛠 Tech Stack
- **Backend**: FastAPI, SQLite, SQLAlchemy, Hugging Face Transformers, PyTorch  
- **Frontend**: React (Vite), JavaScript, Fetch API  
- **Other**: Requests (data collector), CORS, JSON API  

## ⚡ Run Locally
Clone and set up:

```bash
# Clone repository
git clone https://github.com/<your-username>/content-safety-dashboard.git
cd content-safety-dashboard

Backend (FastAPI)

# create venv
python3 -m venv .venv
source .venv/bin/activate   # Windows: .\.venv\Scripts\activate

# install deps
pip install fastapi uvicorn sqlalchemy pydantic requests torch transformers

uvicorn api.main:app --reload --port 8000

cd web
npm install
npm run dev
