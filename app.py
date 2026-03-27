import os
import shutil
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from pydantic import BaseModel
from rq.job import Job
import json

from config import settings
from storage import db
from scorer import scorer
from chatbot import hr_chatbot
from tasks import process_resume_task, send_email_task, queue, redis_conn

app = FastAPI(title=settings.APP_NAME)

# Models
class JobCreate(BaseModel):
    title: str
    description: str
    required_skills: List[str]
    min_experience: int

class ChatQuery(BaseModel):
    question: str

class CompareRequest(BaseModel):
    candidate_ids: List[int]
    job_id: int

class EmailRequest(BaseModel):
    candidate_id: int
    subject: str
    template_type: str

# Endpoints

@app.get("/")
def read_root():
    return {"message": f"Welcome to {settings.APP_NAME} API"}

@app.post("/resumes/upload")
async def upload_resumes(file: UploadFile = File(...)):
    """Uploads a single PDF, saves it, and enqueues processing tasks."""
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF resumes are supported.")
    
    file_path = os.path.join(settings.UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    # Initial DB insertion
    candidate_id = db.insert_candidate({
        "name": file.filename,  # Placeholder until parsed
        "file_path": file_path,
        "status": "pending"
    })
    
    # Enqueue background processing using RQ
    job = queue.enqueue(process_resume_task, file_path, candidate_id)
    
    return {"message": "Uploaded 1 resume.", "task_id": job.id, "candidate_id": candidate_id, "filename": file.filename}


@app.get("/tasks/{task_id}")
def get_task_status(task_id: str):
    """Check RQ task status."""
    try:
        job = Job.fetch(task_id, connection=redis_conn)
        status = job.get_status()
        return {"task_id": task_id, "status": status, "result": job.result, "error": job.exc_info}
    except Exception as e:
        raise HTTPException(status_code=404, detail="Task not found")

@app.post("/jobs")
def create_job(job: JobCreate):
    """Creates a new job requirement."""
    job_id = db.insert_job(job.dict())
    return {"message": "Job created", "job_id": job_id}

@app.get("/jobs")
def list_jobs():
    """List all jobs."""
    with db.get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM jobs")
        return [dict(r) for r in cursor.fetchall()]

@app.get("/candidates")
def list_candidates(min_experience: Optional[int] = None, skill: Optional[str] = None):
    """List candidates, optionally filtered."""
    candidates = db.get_all_candidates()
    
    # Filter
    filtered = []
    for c in candidates:
        try:
            exp = c.get("experience", 0)
            skills = c.get("skills", "[]")
            if isinstance(skills, str):
                skills = json.loads(skills)
                
            if min_experience and exp < min_experience:
                continue
            if skill and skill.lower() not in [s.lower() for s in skills]:
                continue
            filtered.append(c)
        except Exception:
            pass # ignore parse errors for filters
            
    return {"total": len(filtered), "candidates": filtered}

@app.get("/jobs/{job_id}/score")
def score_candidates_for_job(job_id: int):
    """Compute and rank candidates for a given job."""
    job = db.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
        
    job["required_skills"] = json.loads(job["required_skills"]) if isinstance(job["required_skills"], str) else job["required_skills"]
        
    candidates = db.get_all_candidates()
    scored = []
    for c in candidates:
        if c.get("status") != "processed":
            continue
            
        c["skills"] = json.loads(c.get("skills", "[]")) if isinstance(c.get("skills"), str) else c.get("skills")
        c["projects"] = json.loads(c.get("projects", "[]")) if isinstance(c.get("projects"), str) else c.get("projects")
        
        score_data = scorer.evaluate(c, job)
        scored.append(score_data)
        
    # Rank descending
    scored.sort(key=lambda x: x["final_score"], reverse=True)
    return {"job_id": job_id, "rankings": scored}

@app.post("/candidates/compare")
def compare_candidates(req: CompareRequest):
    """Use Candidate Comparison Engine."""
    result = hr_chatbot.compare_candidates(req.candidate_ids, req.job_id)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result

@app.post("/chat")
def chat_with_assistant(query: ChatQuery):
    """Chat endpoint using connected candidates data."""
    response = hr_chatbot.chat(query.question)
    return {"response": response}

@app.post("/emails/send")
def send_email(req: EmailRequest):
    """Manually trigger email to candidate or via automation in RQ."""
    cand = db.get_candidate(req.candidate_id)
    if not cand or not cand["email"]:
        raise HTTPException(status_code=404, detail="Candidate or valid email not found")
        
    job = queue.enqueue(send_email_task, cand["email"], req.subject, req.template_type, cand.get("name", "Candidate"))
    return {"message": "Email enqueued", "task_id": job.id}
