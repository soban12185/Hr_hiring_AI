# AI Hiring Assistant Platform

A production-style HR assistant powered by FastAPI, LangChain, Qdrant, Redis, and RQ. 
Extracts structured data from resumes, embeds using HuggingFace `sentence-transformers`, searches with Qdrant, scores candidates against job requirements, and provides a Conversational HR UI.

## Features
- **Resume Ingestion**: Async PDF uploading and parsing into structured fields (skills, experience, projects).
- **RAG Pipeline**: Semantic search via vector database (Qdrant).
- **Candidate Scoring**: Weights skills (50%), experience (30%), projects (20%).
- **Conversational Chatbot**: Chat endpoint to ask "Who is best for ML?" using Langchain and Vector Context.
- **Candidate Comparison**: AI-powered pros and cons text generator.
- **Background Processing**: Jobs dispatched natively on Redis (RQ) to speed up FastAPI endpoints.
- **Automated Emails**: Integrated logic for sending accepted/rejected notes via STMP.

## Setup Instructions

1. **Install Requirements**
```bash
pip install -r requirements.txt
```

2. **Start Backend Services**
Make sure Docker Desktop is available, then start Qdrant and Redis:
```bash
docker-compose up -d
```

3. **Set your `.env` (Optional but needed for the Chatbot / Parser LLM)**
```ini
OPENAI_API_KEY=sk-...
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=hr@example.com
SMTP_PASSWORD=your_app_password
```

4. **Start the RQ Worker**
In a separate terminal, to process PDF background jobs:
```bash
python worker.py
```

5. **Start FastAPI**
```bash
uvicorn app:app --reload --port 8000
```
Then navigate to `http://localhost:8000/docs` to test endpoints.

## Architecture

- `app.py`: FastAPI Routes configuration.
- `config.py`: Environment and secrets variables using Pydantic.
- `rag_pipeline.py`: Qdrant client connection and HuggingFace Text Embeddings setup.
- `parser.py`: PDF document processing into JSON via Langchain OpenAI struct output.
- `scorer.py`: Calculates similarity of text inputs and vector arrays.
- `chatbot.py`: Generative context extraction and QA LLM prompting.
- `tasks.py` & `worker.py`: Background job consumers attached to Redis.
- `storage.py`: Core SQLite implementation (jobs & candidates tables).

- Project Structure
.
├── app.py               # FastAPI application
├── parser.py            # Resume parsing pipeline
├── rag_pipeline.py      # Qdrant retrieval & embeddings
├── scorer.py            # Candidate ranking engine
├── chatbot.py           # Conversational HR assistant
├── tasks.py             # Background processing tasks
├── worker.py            # Redis RQ worker
├── storage.py           # SQLite database operations
├── config.py            # Environment configuration
├── docker-compose.yml
├── requirements.txt
└── README.md
