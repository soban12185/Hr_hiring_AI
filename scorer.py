import numpy as np
import json
from typing import Dict, Any
from langchain_community.embeddings import HuggingFaceEmbeddings

class CandidateScorer:
    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    def cosine_similarity(self, vec1, vec2) -> float:
        v1 = np.array(vec1)
        v2 = np.array(vec2)
        if np.linalg.norm(v1) == 0 or np.linalg.norm(v2) == 0:
            return 0.0
        return np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))

    def evaluate(self, candidate: Dict[str, Any], job: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate candidate against job requirements to produce a weighted score.
        50% skills, 30% experience, 20% projects.
        """
        # Parse inputs
        job_skills = " ".join(job.get("required_skills", []))
        candidate_skills = " ".join(json.loads(candidate.get("skills", "[]")) if isinstance(candidate.get("skills"), str) else candidate.get("skills", []))
        
        # Skill Similarity
        if not candidate_skills or not job_skills:
            skill_score = 0.0
        else:
            job_skill_emb = self.embeddings.embed_query(job_skills)
            cand_skill_emb = self.embeddings.embed_query(candidate_skills)
            skill_score = self.cosine_similarity(job_skill_emb, cand_skill_emb)
            
        # Experience Relevance
        required_exp = job.get("min_experience", 0)
        candidate_exp = candidate.get("experience", 0)
        
        if required_exp > 0:
            exp_score = min(candidate_exp / required_exp, 1.2) # Bonus up to 1.2 for over-experience
            exp_score = max(0.0, exp_score)
        else:
            exp_score = 1.0 if candidate_exp > 0 else 0.5

        if exp_score > 1.0:
            exp_score = 1.0

        # Project Relevance
        job_desc = job.get("description", "")
        cand_projects = " ".join(json.loads(candidate.get("projects", "[]")) if isinstance(candidate.get("projects"), str) else candidate.get("projects", []))
        
        if not cand_projects or not job_desc:
            proj_score = 0.0
        else:
            job_desc_emb = self.embeddings.embed_query(job_desc)
            cand_proj_emb = self.embeddings.embed_query(cand_projects)
            proj_score = self.cosine_similarity(job_desc_emb, cand_proj_emb)
            
        # Ensure non-negative bounds
        skill_score = max(0.0, float(skill_score))
        exp_score = max(0.0, float(exp_score))
        proj_score = max(0.0, float(proj_score))

        # Weights: 50%, 30%, 20%
        final_score = (skill_score * 0.5) + (exp_score * 0.3) + (proj_score * 0.2)
        
        return {
            "candidate_id": candidate.get("id"),
            "job_id": job.get("id"),
            "final_score": round(final_score, 4),
            "breakdown": {
                "skills_score": round(skill_score, 4),
                "experience_score": round(exp_score, 4),
                "projects_score": round(proj_score, 4)
            },
            "explanation": f"Skills matched to {round(skill_score*100)}%. Experience ratio is {round(exp_score*100)}%. Project relevance is {round(proj_score*100)}%."
        }

scorer = CandidateScorer()
