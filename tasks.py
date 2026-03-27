import os
import smtplib
from email.message import EmailMessage
from typing import Dict, Any, List

from redis import Redis
from rq import Queue

from config import settings
from parser import parse_resume
from rag_pipeline import rag_pipeline
from storage import db

redis_conn = Redis.from_url(settings.REDIS_URL)
queue = Queue("hr_tasks", connection=redis_conn)

def process_resume_task(file_path: str, candidate_id: int):
    """
    RQ Task to parse resume, extract structured data, insert vector chunks.
    """
    try:
        # 1. Parse structured data
        parsed_data = parse_resume(file_path)
        
        # 2. Update metadata in Database
        with db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE candidates
                SET name = ?, email = ?, phone = ?, skills = ?, experience = ?, projects = ?, raw_text = ?, status = 'processed'
                WHERE id = ?
            """, (
                parsed_data.get("name", "Unknown"),
                parsed_data.get("email", ""),
                parsed_data.get("phone", ""),
                str(parsed_data.get("skills", [])),
                parsed_data.get("experience_years", 0),
                str(parsed_data.get("projects", [])),
                parsed_data.get("raw_text", ""),
                candidate_id
            ))
        
        # 3. Vector Embeddings
        metadata = {
            "candidate_id": candidate_id,
            "name": parsed_data.get("name", "Unknown"),
            "email": parsed_data.get("email", "")
        }
        rag_pipeline.ingest_resume(file_path, metadata)
        
        return f"Processed candidate {candidate_id} successfully."
    except Exception as e:
        with db.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE candidates SET status = 'failed' WHERE id = ?", (candidate_id,))
        raise e

def send_email_task(recipient_email: str, subject: str, template_type: str, candidate_name: str):
    """
    RQ Task to send automated emails.
    """
    if template_type == "selected":
        body = f"Dear {candidate_name},\n\nWe are pleased to inform you that your profile has been selected for the next round.\n\nBest Regards,\nHR Team"
    elif template_type == "rejected":
        body = f"Dear {candidate_name},\n\nThank you for applying. Unfortunately, we will not proceed with your application at this time.\n\nBest Regards,\nHR Team"
    elif template_type == "interview":
        body = f"Dear {candidate_name},\n\nWe would like to invite you for an interview. Please let us know your availability.\n\nBest Regards,\nHR Team"
    else:
        body = f"Hello {candidate_name},\n\nThis is a notification from our HR system."

    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] = settings.SMTP_USER
    msg['To'] = recipient_email
    msg.set_content(body)

    try:
        # Use simple SMTP for demonstration (might fail if no real creds or TLS required)
        with smtplib.SMTP(settings.SMTP_SERVER, settings.SMTP_PORT) as server:
            server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.send_message(msg)
        return f"Email sent to {recipient_email}"
    except Exception as e:
        print(f"Failed to send email to {recipient_email}: {e}")
        return f"Failed: {str(e)}"
