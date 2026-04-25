# 🤖 AI-Powered SQL Generator

Convert natural language into SQL queries using LLM + FastAPI + Streamlit.

## 🚀 Features
- Natural Language → SQL
- Query Execution on MySQL
- Context-aware queries
- Auto data visualization
- Database explorer (tables, columns)

## 🛠 Tech Stack
- FastAPI
- Streamlit
- MySQL
- SQLAlchemy
- Groq API (LLM)

## ▶️ Run Locally

```bash
pip install -r requirements.txt
uvicorn app:app --reload
streamlit run ui.py