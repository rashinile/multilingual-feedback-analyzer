# Multilingual Feedback Analyzer

A production-ready web application that analyzes customer feedback in multiple languages and provides actionable insights — running **100% locally** with open-source NLP models and Ollama.

![Stack](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-61DAFB?style=flat&logo=react&logoColor=black)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat&logo=sqlite&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-Local_LLM-black?style=flat)

## Features

- **Single review analysis** — language detection, sentiment, keywords, entities, topics
- **Batch CSV upload** — process hundreds of reviews; one bad row never crashes the batch
- **Analytics dashboard** — sentiment, language, topic distributions, trends, top keywords
- **Review explorer** — search, filter, paginate, delete
- **Ask AI** — local Mistral via Ollama for business insights (graceful fallback if unavailable)

## Tech Stack

| Layer | Technologies |
|-------|-------------|
| Backend | FastAPI, Uvicorn, Pydantic v2, SQLAlchemy Async, SQLite, Pandas |
| Frontend | React 18, Vite, Recharts, Lucide React |
| NLP | langdetect, XLM-RoBERTa sentiment, KeyBERT, BERTopic, spaCy `xx_ent_wiki_sm` |
| LLM | Ollama + Mistral + LangChain Community |

## Prerequisites

- **Python 3.10+**
- **Node.js 18+**
- **Ollama** (optional, for Ask AI) — [https://ollama.com](https://ollama.com)

## Installation

### 1. Clone and enter the project

```bash
cd "Multilingual Feedback Analyzer"
```

### 2. Backend setup

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
python -m spacy download xx_ent_wiki_sm
```

> **Note:** First run downloads Hugging Face models (~1–2 GB). This happens once and is cached locally.

### 3. Frontend setup

```bash
cd ../frontend
npm install
```

### 4. Ollama + Mistral (optional, for Ask AI)

```bash
# Install Ollama from https://ollama.com, then:
ollama pull mistral
ollama serve   # Usually runs automatically as a system service
```

## Running the Application

### Option A — One command (Git Bash / macOS / Linux)

```bash
chmod +x start.sh
./start.sh
```

### Option B — Windows batch file

```bat
start.bat
```

### Option C — Manual (two terminals)

**Terminal 1 — Backend:**

```bash
cd backend
# activate venv first
uvicorn main:app --reload
```

**Terminal 2 — Frontend:**

```bash
cd frontend
npm run dev
```

Open **http://127.0.0.1:5173** in your browser.

- API: http://127.0.0.1:8000
- API docs: http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/analyze` | Analyze a single review |
| `POST` | `/api/analyze/batch` | Upload CSV for batch analysis |
| `GET` | `/api/reviews` | List/search/filter reviews |
| `GET` | `/api/analytics` | Dashboard analytics data |
| `POST` | `/api/ask` | Ask AI about feedback data |
| `DELETE` | `/api/reviews/{id}` | Delete a review |
| `GET` | `/api/health` | Health check + Ollama status |

## CSV Batch Format

Required column: `text`  
Optional column: `source`

Example (`sample_reviews.csv` included in project root):

```csv
text,source
"Great product, fast delivery!",amazon
"Terrible support experience.",support
```

## Project Structure

```
Multilingual Feedback Analyzer/
├── backend/
│   ├── main.py                 # FastAPI entry point
│   ├── config.py
│   ├── requirements.txt
│   ├── database/               # SQLAlchemy models, session, seed
│   ├── pipeline/               # NLP singletons (sentiment, keywords, NER, topics)
│   ├── schemas/                # Pydantic models
│   ├── services/               # Business logic
│   └── routers/                # API routes
├── frontend/
│   ├── src/
│   │   ├── api/                # Fetch client
│   │   ├── components/         # UI components
│   │   └── pages/              # Live Feed, Analytics, Ask AI, Submit
│   └── package.json
├── sample_reviews.csv
├── start.sh
├── start.bat
└── README.md
```

## NLP Pipeline

Each review passes through:

1. **Language detection** — `langdetect`
2. **Sentiment analysis** — `cardiffnlp/twitter-xlm-roberta-base-sentiment`
3. **Keyword extraction** — KeyBERT + `paraphrase-multilingual-MiniLM-L12-v2`
4. **Entity extraction** — spaCy `xx_ent_wiki_sm`
5. **Topic identification** — BERTopic (batch) / keyword inference (single)

All models load **once** via singleton pattern. Failed stages use fallbacks — the API never crashes.

## Ask AI Examples

- *What are customers complaining about most?*
- *Which language has the most negative reviews?*
- *What topics are trending?*
- *Summarize overall customer sentiment.*

If Ollama is unavailable, the app shows a warning and continues working normally.

## Database

SQLite database: `backend/feedback.db`

Seeded automatically with 12 multilingual sample reviews on first startup.

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Backend offline in UI | Run `uvicorn main:app --reload` from `backend/` |
| spaCy model missing | `python -m spacy download xx_ent_wiki_sm` |
| Slow first analysis | Models download on first request — wait 1–3 min |
| Ollama unavailable | Install Ollama, run `ollama pull mistral` |
| CORS errors | Ensure backend runs on port 8000, frontend on 5173 |

## License

MIT — Free for personal and commercial use. All NLP models are open-source with their respective licenses.
