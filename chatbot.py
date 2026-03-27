import json
from typing import List, Dict, Any
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from config import settings
from rag_pipeline import rag_pipeline
from storage import db

class HRAssistantChatbot:
    def __init__(self):
        if settings.OPENAI_API_KEY:
            self.llm = ChatOpenAI(
                model="gemini-1.5-pro", # or gemini-1.5-flash
                temperature=0.2,
                api_key=settings.OPENAI_API_KEY,
                base_url=settings.OPENAI_BASE_URL
            )
        else:
            self.llm = None

    def compare_candidates(self, candidate_ids: List[int], job_id: int) -> Dict[str, Any]:
        """
        Compare candidates using an LLM to generate reasoning, strengths, weaknesses.
        """
        if not self.llm:
            return {"error": "LLM not configured"}

        candidates_data = []
        for cid in candidate_ids:
            cand = db.get_candidate(cid)
            if cand:
                candidates_data.append(cand)
        
        job = db.get_job(job_id)
        if not job:
            return {"error": "Job not found"}

        prompt = PromptTemplate(
            template="""You are an expert HR recruiter. Compare the following candidates for the target job role.
Job Title: {job_title}
Job Description: {job_desc}
Required Skills: {req_skills}

Candidates:
{candidates_json}

Provide a comparative summary. Conclude with a clear recommendation on who is best suited for the role and why.
Highlight strengths and weaknesses for each candidate.
Format the output clearly.""",
            input_variables=["job_title", "job_desc", "req_skills", "candidates_json"]
        )

        message = prompt.format(
            job_title=job["title"],
            job_desc=job["description"],
            req_skills=job["required_skills"],
            candidates_json=json.dumps(candidates_data, indent=2)
        )

        response = self.llm.invoke(message)
        return {"comparison": response.content}

    def chat(self, user_query: str) -> str:
        """
        Conversational HR chatbot.
        Retrieves context using RAG on Qdrant and returns a response.
        """
        if not self.llm:
            return "Error: LLM not configured."

        # Simplistic Retrieval: grab related vector chunks from Qdrant
        retrieved_docs = rag_pipeline.retrieve_candidates(user_query, k=5)
        
        context_str = ""
        for item in retrieved_docs:
            metadata = item["metadata"]
            name = metadata.get("name", "Unknown")
            context_str += f"Candidate: {name}\nExcerpt: {item['content']}\n\n"

        prompt = PromptTemplate(
            template="""You are a helpful HR Assistant Chatbot. Use the following context about candidates to answer the HR professional's question.
If the context is insufficient, state that you don't have enough information. Do not invent answers.

Context:
{context}

Question: {question}

Answer text in conversational style:""",
            input_variables=["context", "question"]
        )

        message = prompt.format(
            context=context_str if context_str else "No specific candidates found.",
            question=user_query
        )

        response = self.llm.invoke(message)
        return response.content

hr_chatbot = HRAssistantChatbot()
