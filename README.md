# AI Hiring Assistant Platform

An AI-powered recruitment platform built using **FastAPI**, **LangChain**, **OpenAI**, **Qdrant**, **Redis**, and **Docker**. The application automates resume parsing, semantic candidate matching, AI-assisted evaluation, and conversational HR support through a Retrieval-Augmented Generation (RAG) pipeline.

---

# Overview

The AI Hiring Assistant Platform streamlines the recruitment process by enabling recruiters to upload resumes, analyze candidate profiles, perform semantic searches, compare applicants, and interact with candidate information using natural language.

The system combines Large Language Models (LLMs), vector search, and asynchronous processing to improve hiring efficiency and reduce manual screening effort.

---

# Features

* Resume upload and PDF parsing
* Structured candidate information extraction
* Semantic resume matching using vector embeddings
* AI-powered candidate evaluation
* Candidate ranking based on skills, experience, and projects
* Resume comparison using LLM-generated insights
* Conversational HR assistant
* Background job processing with Redis and RQ
* Email notifications for recruitment workflow
* RESTful API built with FastAPI

---

# Tech Stack

| Category              | Technologies                      |
| --------------------- | --------------------------------- |
| Language              | Python                            |
| Backend               | FastAPI                           |
| LLM                   | OpenAI GPT                        |
| AI Framework          | LangChain                         |
| Embeddings            | HuggingFace Sentence Transformers |
| Vector Database       | Qdrant                            |
| Background Processing | Redis, RQ                         |
| Database              | SQLite                            |
| Deployment            | Docker, Docker Compose            |

---

# System Architecture

```text
                Recruiter
                    │
                    ▼
            FastAPI REST API
                    │
        ┌───────────┼───────────┐
        ▼                       ▼
 Resume Upload            Chat Interface
        │                       │
        ▼                       ▼
 Resume Parser           LangChain + OpenAI
        │                       │
        ▼                       │
 Candidate Data                │
        │                       │
        ▼                       │
 Sentence Embeddings            │
        │                       │
        ▼                       │
 Qdrant Vector Database ◄────────┘
        │
        ▼
 Candidate Ranking Engine
        │
        ▼
 AI Evaluation Report
```

---

# Project Structure

```text
AI-Hiring-Assistant/
│
├── app.py                 # FastAPI application
├── parser.py              # Resume parsing pipeline
├── rag_pipeline.py        # Embedding generation and Qdrant retrieval
├── scorer.py              # Candidate ranking logic
├── chatbot.py             # Conversational HR assistant
├── storage.py             # SQLite database operations
├── tasks.py               # Background processing tasks
├── worker.py              # Redis RQ worker
├── config.py              # Environment configuration
├── requirements.txt
├── docker-compose.yml
└── README.md
```

---

# Installation

## Clone the Repository

```bash
git clone https://github.com/soban12185/Hr_hiring_AI.git
cd Hr_hiring_AI
```

## Install Dependencies

```bash
pip install -r requirements.txt
```

## Configure Environment Variables

Create a `.env` file.

```env
OPENAI_API_KEY=your_openai_api_key

SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email
SMTP_PASSWORD=your_password
```

---

## Start Required Services

```bash
docker-compose up -d
```

---

## Start Redis Worker

```bash
python worker.py
```

---

## Run the FastAPI Application

```bash
uvicorn app:app --reload
```

API Documentation:

```text
http://localhost:8000/docs
```

---

# API Capabilities

* Upload resumes
* Parse PDF resumes
* Generate candidate embeddings
* Semantic resume search
* Candidate ranking
* Resume comparison
* AI-powered candidate evaluation
* Conversational HR assistant
* Email notification workflow

---

# Screenshots

Add screenshots of:

* Dashboard
* Resume Upload
* Candidate Ranking
* Candidate Comparison
* HR Chat Assistant
* FastAPI Swagger Documentation

---

# Future Improvements

* Multi-user authentication
* Job description management
* Interview scheduling
* Analytics dashboard
* Candidate feedback tracking
* Resume recommendation engine
* Support for multiple vector databases

---

# Author

**Soban S**

AI Engineer | Generative AI Engineer | Python Developer

Email: **[sobansoban12185@gmail.com](mailto:sobansoban12185@gmail.com)**

GitHub: **https://github.com/soban12185**

LinkedIn: **https://linkedin.com/in/soban-s-884759297**

---

# License

This project is licensed under the MIT License.
