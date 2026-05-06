# FactCheck Agent — AI-Powered Claim Verification

A full-stack web application that automates fact-checking of PDF documents. Upload a PDF, and the system will extract factual claims, verify them against live web data, and flag each as **Verified**, **Inaccurate**, or **False**.

## Architecture

```
┌──────────────┐       POST /fact-check       ┌──────────────────┐
│   React UI   │  ──────────────────────────>  │  FastAPI Backend  │
│  (Vite)      │  <──────────────────────────  │                  │
└──────────────┘       JSON Results            │  1. PDF Parse     │
                                               │  2. Gemini AI     │
                                               │  3. Tavily Search │
                                               └──────────────────┘
```

## Tech Stack

| Layer     | Technology                          |
|-----------|-------------------------------------|
| Frontend  | React + Vite, Framer Motion, Axios  |
| Backend   | FastAPI, pdfplumber                 |
| AI        | Google Gemini 1.5 Flash             |
| Search    | Tavily Search API                   |

## Setup

### 1. Backend

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your API keys
python main.py
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

### 3. API Keys Required

- **GEMINI_API_KEY**: Get from [Google AI Studio](https://aistudio.google.com/)
- **TAVILY_API_KEY**: Get from [Tavily](https://tavily.com/)

## How It Works

1. **Upload** — User uploads a PDF document
2. **Extract** — pdfplumber extracts text; Gemini identifies factual claims
3. **Verify** — Each claim is searched via Tavily; Gemini analyzes results
4. **Report** — Claims are flagged as Verified / Inaccurate / False with confidence scores and sources
